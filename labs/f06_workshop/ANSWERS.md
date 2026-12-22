# F6 answer key

Steps in order: folder, python (3.10 or newer), git, environment. The default run
shows a good setup (PASS) and a broken one (old Python 3.8, no environment) that
fails first at `python`. Run `python -B -m labs.f06_workshop.check --here` for your own machine.

## Exercises in the chapter

Exercise 1: a folder holds files. A repository is a folder that Git tracks, with its history.
Wrong answer: "a repository is a folder on the internet". Yours is on your own disk.

Exercise 2: the terminal uses the environment's own copy of Python and its packages, and the
prompt shows `(.venv)`. Wrong answer: "it installs Python again".

Exercise 3: `python --version`, or `python3 --version` on some macOS and Linux machines. Wrong
answer: `python version`, which looks for a file named "version".

Exercise 4: the terminal was open before the install, so open a new one; or Python was not
added to the path, so run the installer again and tick that box. On macOS and Linux, also try
`python3`. Wrong answer: "the lab is broken". The lab has not started.

Exercise 5: the script needs the book's files before anything else, and the environment is a
folder made inside the repository folder. Wrong answer: "the order is alphabetical".

Exercise 6: after you install Python and Git and open a new terminal, on Windows:

```
python --version
git --version
git clone https://github.com/peterbamuhigire/systems-design-book
cd systems-design-book
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m labs.f06_workshop.check --here
```

On macOS and Linux the activation line is `source .venv/bin/activate`. Wrong answer: running the
check before `cd`, which gives `No module named labs`.

## Write your own

A good answer has at least four items in an order that matters, a test for each that someone
else could repeat, and a fix for each.

Sample: opening a bakery at 05:00.

| Order | Item | Value | How it was checked | Fix if it fails |
|---|---|---|---|---|
| 1 | Power | On | The light over the oven | Start the generator |
| 2 | Oven | 220 °C | The dial, after 20 minutes | Call the repairer; sell yesterday's bread |
| 3 | Flour | 25 kg | The scale | Buy one bag from the shop next door |
| 4 | Yeast | 500 g, in date | The date on the packet | Open the spare packet |

Common mistake: a test such as "the oven is ready". Write what you look at and the value that you
expect. Also check the order: the oven cannot be tested before the power.
