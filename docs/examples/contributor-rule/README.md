# Executable contributor walkthrough

This is the unregistered example from
[the contributor guide](../../contributing-a-rule.md). Copying it into an isolated
project does not add a card to the real catalog or expose a browser evaluator.
The card, eight independent hand fixtures and native Python predicate are
complete teaching inputs. Other language implementations remain unavailable.

`scripts/contributor_example.py` exports the existing Python framework, common
schemas and this single card into an ordinary temporary directory. It applies
the four documented registration edits to that private engine copy. It never
edits the maintained engine or generates a predicate from typed logic. The
figure generator creates explanatory graph data only.

Run the walkthrough from the repository root:

```sh
uv run python scripts/contributor_example.py prepare /tmp/oba-contributor-demo
uv run python scripts/contributor_example.py run /tmp/oba-contributor-demo --out /tmp/oba-contributor-demo-results
```

Use new directories. The run refuses existing output and verifies the prepared
input manifest before loading an evaluator. It calls the actual conformance CLI
entry point, preserves each full result before comparison and stops on the first
mismatch. Eight passing tutorial cases are local evidence for this contribution
path. They do not refresh the production reports or establish a new catalog rule.
