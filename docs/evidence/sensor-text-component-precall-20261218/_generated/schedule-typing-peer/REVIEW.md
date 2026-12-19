# Schedule typing correction source peer

SOURCE CLEAR against5882cfc32 for admission.py, clock.py, codec.py, engine.py and metadata.py. Exact before/current files and SHA pins are preserved. After removal of added annotations/identity casts and inversion of the four return-refuse statements, both complete ASTs match. No request/parser predicate, arithmetic, SQL, metadata path/error text, declaration order or output field was changed.

All casts return their existing values; none is a float/array/dtype conversion. Added prepared/seeds/cursor/capability annotations describe existing containers/guards. The capability self-assignment is an identity cast after the unchanged shape guard. Admission.refuse still reads the same policy record and immediately raises the same Refusal(source,kind,path,message); metadata.fail likewise always raises its original class/envelope.

The actual microtick call graph has one call, microtick(clock,path,self.refuse) in Admission.parse. The four new return refuse(...) branches invoke that same nonreturning callback at the same condition and position; its raise prevents any subsequent return or fallthrough in both versions. This clearance is for the closed actual callback, not an arbitrary caller-supplied callback that returns.

No schedule module was imported, compiled, tested or called; no SQL/backend/native call or Root write occurred. Static AST/hash checks only. First reviewer checker incorrectly required every annotated assignment to have a value, hitting the preexisting dataclass field declarations; check-first.py/first.stderr are retained, correction leaves no-value declarations unchanged. No source fix was needed.
