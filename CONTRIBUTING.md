# Contributing

Thank you for looking at this project. It is a personal tool that I share in the state it is in, so please keep
these points in mind:

- **Bug reports are welcome.** Open an issue and say what you did, what you expected and what happened. The last
  lines of `logs/runner.log` help a lot. Please also say which graphics card and which ComfyUI version you use.
- **Small fixes are welcome.** For a bigger change, open an issue first so we can talk about it before you spend time.
- **I cannot promise support** or quick answers.

## Before you send a change

- Run the tests: `.venv\Scripts\python.exe -m unittest`. They need no graphics card and draw nothing.
- Keep it simple. The web page uses only Python's standard library and plain JavaScript, with no build step. Please
  keep it that way.
- Write messages and comments in plain, simple English. Many users are not native speakers.
- Do not add files from your own games or your own project files (`projects/` is ignored by Git except `demo.json`).
- Do not add model files. Models are downloaded by `setup/download-models.bat`. If you add a model, add its recipe in
  `studio/recipes.py`, its download line in that script, and its licence in the README table.

## Licence

By contributing you agree that your contribution is shared under the [MIT licence](LICENSE) of this project.
