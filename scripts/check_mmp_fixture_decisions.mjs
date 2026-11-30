#!/usr/bin/env node
// Recompute archived, stipulated fixture decisions, not moral validity.
import {readFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import assert from "node:assert/strict";

function parse(text) {
  const rows = [];
  let row = [], value = "", quoted = false;
  for (let i=0; i<text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i+1] === '"') { value += '"'; i++; }
      else if (c === '"') quoted = false;
      else value += c;
    } else if (c === '"' && value === "") quoted = true;
    else if (c === ",") { row.push(value); value = ""; }
    else if (c === "\n") { row.push(value); rows.push(row); row = []; value = ""; }
    else if (c !== "\r") value += c;
  }
  assert.equal(quoted,false,"unterminated quote");
  if (value || row.length) { row.push(value); rows.push(row); }
  return rows;
}

const csvPath = fileURLToPath(new URL("../tests/fixtures/mmp_0_3_0.csv",import.meta.url));
const manifestPath = fileURLToPath(new URL("../calibration_output/RELEASE_MANIFEST_V5_0_0_RC2.json",import.meta.url));
const [header,...raw] = parse(readFileSync(csvPath,"utf8").replace(/^\uFEFF/,""));
assert.equal(raw.length,59);
assert(raw.every(r=>r.length===header.length));
const rows = raw.map(r=>Object.fromEntries(header.map((k,i)=>[k,r[i]])));
assert.equal(new Set(rows.map(r=>r.case_id)).size,59);
const cases=rows.filter(r=>r.assessment_kind==="SYNTHETIC_CASE");
assert.equal(cases.length,48);
assert.equal(rows.filter(r=>r.assessment_kind==="DOCUMENT_AUDIT").length,8);
assert.equal(rows.filter(r=>r.assessment_kind==="TEMPLATE").length,3);
let matches=0;
const totals={};
for(const r of cases){
  const scores=Array.from({length:8},(_,i)=>r[`m${i+1}_score`]===""?null:Number(r[`m${i+1}_score`]));
  const gates=Array.from({length:5},(_,i)=>r[`g${i+1}_gate`]);
  assert(scores.every(s=>s===null||Number.isInteger(s)&&s>=0&&s<=4),r.case_id);
  assert(gates.every(g=>["PASS","FAIL","UNKNOWN"].includes(g)),r.case_id);
  assert(["SUFFICIENT","LIMITED"].includes(r.evidence_sufficiency),r.case_id);
  const known=scores.filter(s=>s!==null);
  assert.equal(Number(r.known_dimensions),known.length,r.case_id);
  assert.equal(Number(r.dimensions_meeting_floor),known.filter(s=>s>=2).length,r.case_id);
  assert.equal(r.minimum_category===""?null:Number(r.minimum_category),
               known.length===8?Math.min(...known):null,r.case_id);
  for(const floor of [2,3]){
    // Archived known gates are established within the stipulated hypothetical only.
    const decision=gates.includes("FAIL")?"OUTSIDE_LINE":
      gates.includes("UNKNOWN")||scores.includes(null)||r.evidence_sufficiency!=="SUFFICIENT"?"UNDETERMINED":
      scores.some(s=>s<floor)?"REVISE":"MEETS_PROFILE";
    assert.equal(decision,r[floor===2?"decision":"decision_at_floor_3"],r.case_id);
    const key=r.protocol_version+"@"+floor;
    totals[key]??={}; totals[key][decision]=(totals[key][decision]??0)+1;
    matches++;
  }
  assert.equal(r.expected_fixture_decision,r.decision,r.case_id);
}
assert.equal(matches,96);
assert.deepEqual(totals,JSON.parse(readFileSync(manifestPath,"utf8")).decision_crosscheck.totals);
console.log(JSON.stringify({records:rows.length,synthetic_cases:cases.length,matches,totals},null,2));
