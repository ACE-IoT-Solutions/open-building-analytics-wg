The first ad-hoc schema-error discovery used Draft202012Validator without a local
referencing registry. It attempted to resolve logic.schema.json against the schema
https ID and failed DNS, ending as Unresolvable: logic.schema.json. No completed
metadata result or native evaluation was produced. The terminal tool transcript
retains the original exception. This note is not a reconstructed stdout log.
The frozen test_metadata.py explicitly registers local schema resources and rejects
all missing remote retrievals; its first complete383-assertion attempt passed.
