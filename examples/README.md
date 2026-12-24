# Examples

## Start here

`demo-smoke-test.json` is the one example that works on any computer. It uses the `demo` project and asks all four
models to draw the same boulder (compare mode), so you can see that every model is installed and working.

```
.venv\Scripts\python.exe studio.py add examples\demo-smoke-test.json
run-studio.bat
```

It draws 4 pictures into `demo-output/`. If you did not install all four models, remove the missing ones from the
`"models"` list first (`studio.py models` shows which are installed).

## The other files

Everything else in this folder is a real request from my two games, kept so you can read how larger requests are
written. They will not run on your computer as they are:

- they belong to my own projects (`khal-amity`, `trash-yard`), whose project files are not in the repository;
- many start from pictures that live in my game folders (the `"init"` field).

The `.json` files are requests. The `make_*.py` files are the small scripts that wrote them: when a request has many
similar items, it is easier to build the list in Python than to type it. To reuse one, copy it, change `"project"`
to your own project and remove or replace the `"init"` lines.

The fields of a request file are explained in the main [README](../README.md#request-files).
