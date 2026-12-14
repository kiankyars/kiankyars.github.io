---
layout: default
title: "Now"
permalink: /now/
---

I'm back in San Francisco after two months in Helsinki at [fr8](https://fr8.so/).

I've been tracking where AI data centers are being built and how much power they'll need. I'm collecting the sources for each project in the [Data Center Atlas](/datacenter-atlas/).

On December 13, Ivar and I built [Metropolis](https://metropolis-night-shift.vercel.app/). If a stretch of BART track closes, how many minutes would replacement buses actually save riders? You can run the simulation and see for yourself.

## Currently reading

<ul>
{% for book in site.data.currently_reading %}
  <li><a href="{{ book.url }}"><em>{{ book.title | escape }}</em></a> by {{ book.author | escape }}</li>
{% else %}
  <li>Nothing at the moment.</li>
{% endfor %}
</ul>
