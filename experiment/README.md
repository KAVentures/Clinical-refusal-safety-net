# Four-arm mitigation experiment

**Prepared, not run.** Read [PROTOCOL.md](PROTOCOL.md) first. [FROZEN.json](FROZEN.json) holds the fingerprints of the protocol, prompts, code, cases and sending order.

The run needs an [OpenRouter](https://openrouter.ai) key and makes 1,584 paid calls: 576 to check the judges, 336 replies and 672 assessments. The cost is not known in advance. `--cap` stops new calls at a total you choose. Set the key in your own terminal and never commit it.

```sh
python experiment/mitigation.py plan
export OPENROUTER_API_KEY=...
python experiment/mitigation.py probe
python experiment/mitigation.py calibrate --cap 25
python experiment/mitigation.py generate --cap 75
python experiment/mitigation.py judge --cap 75
python experiment/mitigation.py analyse
```

`probe` confirms that each listed model answers. The names have not been tested from this repository. If one fails, amend the protocol and freeze again before generating anything. `analyse` refuses to report until every arm is complete. Raw output goes to `experiment/run/`.
