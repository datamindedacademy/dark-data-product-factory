# Dark data factory

[![Dataminded Academy](https://raw.githubusercontent.com/datamindedacademy/branding/main/assets/badge.svg)](https://github.com/datamindedacademy)
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/datamindedacademy/dark-data-product-factory)

Capstone project of the AI engineering bootcamp.

## The goal

Someone who lives in the Brusselsestraat in Leuven has a neighbour who says it's mostly cars that
pass their door, and that nobody cycles when it rains. She doesn't believe it, so she asks the
city. There's a traffic counter in a window on her street, which means the city can settle the
argument with data.

Your team builds the thing that answers her: a **dark factory**, a line of AI agents that turns a
resident's question into numbers while nobody watches.

![The line: a request goes through intake, implement and review, with a rework loop from review back to implement](docs/line.svg)

Intake reads the request and writes a spec, implement computes the answers, and review sends them
back when they look wrong. If intake decides a request can't be answered, the line stops there and
returns its questions.

All of this already runs. It also scores about 25 out of 100 on the question above, because the
agents don't know how the city counts: which hours of a counter are valid, what a working day is,
when a day counts as rainy. Those rules are in the heads of the city's people, who you'll hear in
[six short interview videos](https://drive.google.com/drive/folders/1leBGKSYqUAYjqGTjc4boun9yTOA5HH-t). Your job is to get them into the agents.

When the capstone ends, every team's factory gets a request nobody has seen. Right answers are 70
of the 100 points. The rest is for cost and speed, for your own benchmark cases, and for
delivering a data product the city can maintain: its data team works with data products in dbt and
expects described models and tested columns.

## Get started

1. Fork this repository, one fork per team.
2. Open a Codespace on your fork (the green *Code* button, tab *Codespaces*). It asks for an
   OpenRouter key, `LLM_API_KEY`, and installs everything. Wait until the terminal says `Setup done.`
3. See what the baseline scores before you change anything:

   ```bash
   factory bench run intake --repeat 3                        # one station, on its benchmark cases
   factory line --issue benchmark/products/fietsers/issue.md  # the whole line, on the question above
   factory score                                              # that run, scored the way the final scores it
   make ask                                                   # or: prompt for your own one-line question
   ```

4. Carry on in [docs/capstone-day.md](docs/capstone-day.md). If you've never used a terminal it
   walks you through nine steps; if you've built agents before it sets you a harder problem.

Working on a laptop? Run `uv sync --extra dev` and `source .venv/bin/activate`, set `LLM_API_KEY`,
and start `make phoenix` in a second terminal to see the traces.

## Read more

- [docs/capstone-day.md](docs/capstone-day.md) has the schedule, the scoring and the rules.
- [agents/README.md](agents/README.md) explains what an agent is made of and how to improve one.
- [docs/benchmark.md](docs/benchmark.md) covers grading, and how to write a case of your own.
- [docs/interviews.md](docs/interviews.md) tells you who is who at the city.
- [data/README.md](data/README.md) lists the tables and says which are real.

Instructors: the final request, its answers and the organiser guide are in the private
[oracle repository](https://github.com/datamindedacademy/dark-data-product-factory-oracle).
