# Factory Exception Triage Report

Triage ID: `triage-cd37c7c03c7f`
Site: `plant-01`
Line: `line-a`
Exception Type: `quality_escape_risk`
Severity: `critical`
Priority Score: `100.0`
Confidence: `0.762`

## Summary
Quality Escape Risk detected on line-a at plant-01. Top risk comes from quality containment assessment with overall severity critical.

## Recommended Actions
* Start containment for suspect product and hold affected lots until the quality leader approves disposition.
* Dispatch maintenance to inspect the linked asset and confirm whether production can continue safely.
* Trace material usage by lot and block further consumption of suspect material until reviewed.
* Create a single exception record with evidence cards, owner, due time, and human approval checkpoint.

## Evidence Cards

### Production impact assessment
Agent: `production-agent`
Severity: `high`
Confidence: `0.87`

Production impact is high for line-a with 79 minute maximum delay.

Facts:
* Production events reviewed: 8
* Average OEE observed: 71.1%
* Maximum schedule delay: 79 minutes
* Stopped events: 0
* Running at risk or minor stop events: 5
Recommendations:
* Open a supervisor led production exception and protect downstream customer commitments.
* Compare current order progress against the next four hours of schedule demand.

### Quality containment assessment
Agent: `quality-agent`
Severity: `critical`
Confidence: `0.91`

Quality risk is critical; top defect is dimension_out_of_tolerance with max scrap 12.00%.

Facts:
* Quality defect events reviewed: 13
* Maximum scrap rate: 12.00%
* Most common defect code: dimension_out_of_tolerance
* Medium or higher quality events: 12
Recommendations:
* Start containment for suspect product and hold affected lots until disposition.
* Compare defect pattern against control plan, inspection records, and recent process changes.

### Maintenance and asset health assessment
Agent: `maintenance-agent`
Severity: `high`
Confidence: `0.89`

Maintenance risk is high; top alarm VIB-221, max z score 5.11.

Facts:
* Maintenance alarms reviewed: 7
* Sensor anomalies reviewed: 10
* Maximum repeated alarm count in two hours: 7
* Maximum anomaly z score: 5.11
* Most frequent alarm code: VIB-221
Recommendations:
* Dispatch maintenance to inspect the equipment before continuing extended production.
* Review the alarm history and verify whether the asset should be locked out under local procedure.

### Supply and lot traceability assessment
Agent: `supply-agent`
Severity: `high`
Confidence: `0.84`

Supply risk is high with 2 lot risk events and 0 shortage signals.

Facts:
* Supplier lot risk events: 2
* Material shortage risk events: 0
* Context lot id: lot-supplier-red-7741
* Most referenced supplier: supplier-red
Recommendations:
* Quarantine suspect material and validate where used before additional consumption.
* Ask supplier quality to review incoming inspection records and lot genealogy.

### Safety and human risk assessment
Agent: `safety-agent`
Severity: `info`
Confidence: `0.3`

Safety risk is info with 0 near miss observations.

Facts:
* Safety observations reviewed: 0
* Near miss observations: 0
* Medium or higher safety events: 0
Recommendations:
* No immediate safety escalation indicated from current evidence.

## Governance Notes
* All high impact actions should remain human approved until your site validates policy and safety controls.
* Treat generated recommendations as decision support, not as a certified manufacturing execution instruction.
* Connect real systems through least privilege MCP tools and log all agent actions for auditability.
