"""DocTypes whose schema ruphasoft_hmis owns.

These DocTypes keep their Python controllers and form scripts here, because both this app
and ruphasoft_hmis import them, but their schema files (``<name>.json``) were removed: the
copy under ruphasoft_hmis is the only one that may be applied.

Why: Frappe re-imports a DocType whenever its file hash differs from the hash stored on the
DocType record. With both apps shipping a schema, every migrate applied this app's older copy
first and ruphasoft_hmis's copy a few seconds later. The older copy narrowed columns in
between (Small Text to varchar(140), Datetime to Date): the time part of a Datetime was cut off
on every migrate, and a value longer than 140 characters aborted the migrate.

A fresh site installs this app before ruphasoft_hmis, so these DocTypes do not exist yet when
this app's own install step runs; ``healthcare.setup`` waits for them (see
``setup_healthcare`` and ``after_app_install``).
"""

HMIS_OWNED_DOCTYPES = (
	"Appointment Type",
	"Appointment Type Service Item",
	"Clinical Procedure",
	"Clinical Procedure Item",
	"Clinical Procedure Template",
	"Codification Table",
	"Complaint",
	"Descriptive Test Result",
	"Descriptive Test Template",
	"Diagnosis",
	"Dosage Form",
	"Drug Prescription",
	"Fee Validity",
	"Fee Validity Reference",
	"Healthcare Activity",
	"Healthcare Practitioner",
	"Healthcare Service Unit",
	"Healthcare Service Unit Type",
	"Healthcare Settings",
	"Inpatient Medication Entry",
	"Inpatient Medication Entry Detail",
	"Inpatient Medication Order",
	"Inpatient Medication Order Entry",
	"Inpatient Occupancy",
	"Inpatient Record",
	"Lab Prescription",
	"Lab Test",
	"Lab Test Group Template",
	"Lab Test Sample",
	"Lab Test Template",
	"Lab Test UOM",
	"Medical Code",
	"Medical Code Standard",
	"Medical Department",
	"Normal Test Result",
	"Normal Test Template",
	"Patient",
	"Patient Appointment",
	"Patient Encounter",
	"Patient Encounter Diagnosis",
	"Patient Encounter Symptom",
	"Patient History Custom Document Type",
	"Patient History Settings",
	"Patient History Standard Document Type",
	"Patient Medical Record",
	"Prescription Dosage",
	"Prescription Duration",
	"Procedure Prescription",
	"Vital Signs",
)

# The DocTypes this app's install step writes to; all are among the DocTypes above.
SETUP_NEEDS = (
	"Medical Department",
	"Lab Test UOM",
	"Prescription Duration",
	"Prescription Dosage",
	"Dosage Form",
	"Patient History Settings",
	"Healthcare Service Unit",
)
