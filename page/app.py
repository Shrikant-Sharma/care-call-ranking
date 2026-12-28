"""Read only the offline summary. No database, model or cloud connection."""
import json
from html import escape
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Care Call Ranking", layout="wide")
data = json.loads((Path(__file__).resolve().parents[1] / "results" / "page.json").read_text("utf-8"))
st.html(Path(__file__).with_name("style.css"))

worlds = {
    "A": "More stays, more benefit",
    "B": "Drug gaps drive benefit",
    "C": "Calls have no effect",
    "D": "No gain after a prior stay",
}
notes = {
    "A": "The chance of benefit rises with each of the first three stays last year.",
    "B": "A gap in a drug supply makes an answered call more likely to help, regardless of prior stays.",
    "C": "No call can remove a stay here. Any estimated benefit or harm comes from chance.",
    "D": "Anyone with a stay last year gains nothing. Among the rest, people with a drug gap gain most.",
}

st.html("""
<div class="care">
  <div class="notice">All people are made up. Call effects are simulated.</div>
  <h1>Who gets a call?</h1>
  <p>Compare seven ways to fill a nurse's monthly call list.</p>
</div>""")
left, right = st.columns([1.4, 1], gap="medium")
with left:
    world = st.selectbox("World", list(worlds), format_func=lambda w: f"{w}  ·  {worlds[w]}")
with right:
    calls = st.segmented_control("Calls per month", [int(k) for k in data["results"]],
                                 default=100, required=True, width="stretch")
rows = data["results"][str(calls)][world]
names = data["rules"]
peak = max(row["truth"][0] for row in rows)


def row_label(name):
    title, _, detail = name.partition(", ")
    return escape(title) + (f"<small>{escape(detail)}</small>" if detail else "")


def result_row(name, row):
    actual = row["truth"][0]
    mean, low, high = row["estimate"]
    width = 100 * actual / peak if peak else 0
    return f"""<tr>
      <th scope="row">{row_label(name)}</th>
      <td><div class="truth"><span class="track"><i style="width:{width:.3f}%"></i></span>
          <strong>{actual:.1f}</strong></div></td>
      <td class="lottery">{mean:.1f}</td>
      <td class="range">{low:.1f} to {high:.1f}</td>
    </tr>"""


st.html(f"""
<section class="care">
  <p class="assumption"><b>World {world}.</b> {notes[world]}</p>
  <h2>Stays avoided per {data["scale"]:,} call offers</h2>
  <p>Each month in {data["year"]}, each rule selects {calls} people.
     An offer starts a {data["wait"]}-day wait, even if the call goes unanswered.</p>
  <table class="scores">
    <thead><tr><th>Ranking rule</th><th>Simulation truth</th>
      <th>Lottery estimate</th><th>95% range</th></tr></thead>
    <tbody>{''.join(result_row(n, row) for n, row in zip(names, rows))}</tbody>
  </table>
  <p class="fine">Truth uses the invented probabilities. The estimate uses the lottery.
     The range covers the middle 95% of {data["repeats"]:,} repeats with the same people.
     These results cannot show whether real calls work.</p>
</section>""")

with st.expander("How far from the best possible list?"):
    details = "".join(f"""<tr><th>{row_label(n)}</th>
      <td>{row['loss']:.1f}</td><td>{row['shared']:.1f}</td></tr>""" for n, row in zip(names, rows))
    st.html(f"""<section class="care"><p>Loss counts how many fewer stays the rule avoids per
      {data['scale']:,} offers than a schedule that knows the future and follows the same limits.
      Shared names count the monthly overlap with the risk list, out of {calls}.</p>
      <table><thead><tr><th>Ranking rule</th><th>Loss</th><th>Shared names</th></tr></thead>
      <tbody>{details}</tbody></table></section>""")

person = data["example"]
ranks = person["ranks"][world]
told, general = ranks["benefits"]
risk, reach = person["risk"], person["reach"]
reasons = [
    "A random draw ignores her history.",
    f"Her plan paid ${person['spending']:,} over the past year.",
    f"She had {person['stays']} stays. Spending breaks ties.",
    f"The model puts her chance of a stay in the next 90 days at {risk:.1%}.",
    f"{risk:.1%} risk × {reach:.1%} chance of answering gives a score of {risk*reach:.1%}.",
    f"With her drug gap flagged, the model predicts a reduction of {told:.3f} stays.",
    f"Using her risk inputs alone, the model predicts a reduction of {general:.3f} stays.",
]


def place(name, rank, reason):
    state = "called" if rank <= calls else "outside"
    status = "Call" if rank <= calls else "Outside list"
    return f"""<tr><th scope="row">{row_label(name)}</th>
      <td><b>#{rank:,}</b><small class="{state}">{status}</small></td>
      <td class="reason">{escape(reason)}</td></tr>"""


st.html(f"""
<section class="care member">
  <div class="eyebrow">January {data['year']} &nbsp; / &nbsp; Fictional example</div>
  <h2>Where would Maya rank?</h2>
  <p>Over the past year, Maya had {person['visits']} visits, {person['stays']} hospital stays
     and a gap in one drug supply. The first {calls} people get a call.</p>
  <table class="example">
    <thead><tr><th>Ranking rule</th><th>Place</th><th>What sets her rank</th></tr></thead>
    <tbody>{''.join(place(*args) for args in zip(names, ranks['places'], reasons))}</tbody>
  </table>
  <p class="fine">Maya is an invented example ranked among {person['candidates']:,} candidates
    in the first draw. She comes last in exact ties and does not affect the results above.
    Model predictions can differ from the simulated truth. A negative reduction means
    the model predicts more stays with an offer.</p>
</section>""")
