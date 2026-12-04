---
theme: ./theme
title: Dataminded Slidev Theme
fonts:
  serif: El Messiri
  sans: DM Sans
transition: slide-left
layout: cover
subtitle: A feature tour of the official Dataminded theme
---

# Fast Lane to <span class="dm-accent">Data Value</span>

---
layout: agenda
label: Contents
---

# Agenda

1. What this deck is
2. Animations & code
3. Content page types
4. Analysis & planning layouts
5. Closing

---
layout: section
---

# Basics

---
layout: default
label: Overview
---

# What this <span class="dm-accent">deck</span> is

The living documentation for the Dataminded theme. Every slide shows a page type
or animation you can copy straight into your own deck.

<v-clicks>

- Real brand backgrounds, logo, colours and fonts, all automatic
- Sixteen ready-made page types
- Click reveals, motion, transitions, magic-move code, and diagrams

</v-clicks>

---
layout: default
label: Animation
---

# Reveal with <span class="dm-accent">clicks</span>

Use `<v-clicks>` to step through a list.

<v-clicks>

- First point appears
- Then the second
- Then the third

</v-clicks>

---
layout: default
label: Animation
---

# Motion with <span class="dm-accent">v-motion</span>

<div
  v-motion
  :initial="{ x: -80, opacity: 0 }"
  :enter="{ x: 0, opacity: 1, transition: { delay: 150 } }"
  class="text-xl mt-8"
>
  This block slides in from the left on enter.
</div>

---
layout: default
label: Columns
---

# Two <span class="dm-accent">columns</span>

<DmColumns class="mt-10">
<DmColumn>

A simple two-column split with the theme's `DmColumns` component: balanced,
padded and on-brand, with the title rule and footer intact.

</DmColumn>
<DmColumn divider>

<v-click>

This right column appears on a single click, `<v-click>` (the singular form),
alongside the split.

</v-click>

</DmColumn>
</DmColumns>

---
layout: default
label: Code
---

# Code that <span class="dm-accent">morphs</span>

````md magic-move
```py
def pipeline(data):
    return data
```
```py
def pipeline(data):
    cleaned = clean(data)
    return cleaned
```
```py
def pipeline(data):
    cleaned = clean(data)
    return load(cleaned)
```
````

---
layout: default
label: Diagram
---

# A <span class="dm-accent">diagram</span>

```mermaid
graph LR
  A[Source] --> B[Ingest]
  B --> C[Transform]
  C --> D[Serve]
```

---
layout: section
---

# Content page types

---
layout: values
---

# Company <span class="dm-accent">Values</span>

::badges::

<DmIconBadge icon="i-ph-brain-bold" label="Clever" />
<DmIconBadge icon="i-ph-lightbulb-bold" label="Innovative" />
<DmIconBadge icon="i-ph-handshake-bold" label="Helpful" />
<DmIconBadge icon="i-ph-smiley-bold" label="Humble" />
<DmIconBadge icon="i-ph-lightning-bold" label="Energetic" />

---
layout: default
label: Columns
---

# Executive <span class="dm-accent">summary</span>

<DmColumns class="mt-4">
<DmColumn header="Objectives" tone="navy">

- Translate strategy into capabilities
- Reiterate the RfP objectives

</DmColumn>
<DmColumn header="Solution" tone="navy" divider>

- Main components of the solution
- Project time frame

</DmColumn>
<DmColumn header="Outcomes" tone="navy" divider>

- A clear recommendation
- Measurable impact

</DmColumn>
</DmColumns>

---
layout: cards
---

# Header <span class="dm-accent">cards</span>

::cards::

<DmCard header="Objectives" tone="violet">

- Validate the pain points
- Prioritise the roadmap

</DmCard>
<DmCard header="Solution" tone="violet">

- Platform & product thinking
- Self-serve data products

</DmCard>
<DmCard header="Outcomes" tone="navy">

- Faster time to value
- Lower run cost

</DmCard>

---
layout: default
label: Steps
---

# A four-step <span class="dm-accent">approach</span>

<DmSteps dir="horizontal" class="mt-8">
<DmStep n="01" label="Understand">Validate pain points to understand the starting point.</DmStep>
<DmStep n="02" label="Identify">Explore and shortlist the solution options.</DmStep>
<DmStep n="03" label="Test">Build and evaluate against the goals.</DmStep>
<DmStep n="04" label="Decide">Recommend the investment decision.</DmStep>
</DmSteps>

---
layout: default
label: Steps
---

# Vertical <span class="dm-accent">steps</span>

<DmSteps dir="vertical" class="mt-6">
<DmStep n="1" label="Understand the problem">Exploratory customer interviews.</DmStep>
<DmStep n="2" label="Identify the solution">Assess options against constraints.</DmStep>
<DmStep n="3" label="Test & iterate">Prototype and validate.</DmStep>
</DmSteps>

---
layout: section
---

# Analysis & planning

---
layout: default
label: Roadmap
---

# Four main <span class="dm-accent">phases</span>

<DmProcess class="mt-8">
<DmPhase label="Discover" />
<DmPhase label="Design" />
<DmPhase label="Build" />
<DmPhase label="Run" />
</DmProcess>

<DmColumns class="mt-8">
<DmColumn>

**Discover**: assess the current state.

</DmColumn>
<DmColumn>

**Design**: target architecture.

</DmColumn>
<DmColumn>

**Build**: ship the platform.

</DmColumn>
<DmColumn>

**Run**: operate and improve.

</DmColumn>
</DmColumns>

---
layout: default
label: Value
---

# The value we <span class="dm-accent">deliver</span>

<DmImpact class="mt-6">
<DmImpactRow icon="i-ph-sliders-horizontal-bold" label="Platform">

Extensive experience building **strong data platforms** adapted to your context.

</DmImpactRow>
<DmImpactRow icon="i-ph-stack-bold" label="Products">

Reusable **data products** that shorten time to insight.

</DmImpactRow>
<DmImpactRow icon="i-ph-git-branch-bold" label="Ways of working">

Embedded **engineering practices** your teams keep after we leave.

</DmImpactRow>
</DmImpact>

---
layout: default
label: Comparison
---

# Pros, cons & <span class="dm-accent">advice</span>

<DmComparison :rows="['Pros', 'Cons', 'Advice']" :cols="['Option A', 'Option B']" class="mt-4">
<template #r0c0>Fast to deliver, low risk.</template>
<template #r0c1>Highly scalable.</template>
<template #r1c0>Limited flexibility.</template>
<template #r1c1>Higher upfront cost.</template>
<template #r2c0>Best for a quick win.</template>
<template #r2c1>Best for the long term.</template>
</DmComparison>

---
layout: default
label: Risk matrix
---

# Risk <span class="dm-accent">assessment</span>

<div style="height: 340px" class="mt-4">
<DmMatrix
  yLabel="Impact" yLow="Low" yHigh="High"
  xLabel="Likelihood" xLow="Low" xHigh="High"
  :points="[
    { label: 'A', x: 82, y: 78 },
    { label: 'B', x: 60, y: 70 },
    { label: 'C', x: 55, y: 58 },
    { label: 'D', x: 24, y: 40 },
    { label: 'E', x: 48, y: 34 },
    { label: 'F', x: 34, y: 18 },
  ]"
/>
</div>

---
layout: default
label: Model
---

# Responsibility <span class="dm-accent">model</span>

<div style="height: 340px" class="mt-4">
<DmStaircase
  yLabel="Responsibility (Client)"
  xLabel="Responsibility Dataminded"
  :steps="[
    { label: 'Experimentation', tone: 'lilac' },
    { label: 'Self-Service', tone: 'yellow' },
    { label: 'Coached', tone: 'coral' },
    { label: 'As-a-service', tone: 'magenta' },
    { label: 'Run', tone: 'navy' },
  ]"
/>
</div>

---
layout: statement
---

# Empower people with the tools they know

---
layout: quote
title: Focus on what matters
---

To allow you to focus on what really matters

---
layout: thanks
title: Thank you
---

# Thank you
