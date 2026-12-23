# Where ARIS comes from

The project was founded in 2022, from an idea that only wanted to solve one problem: sending the same information to all the drones
at once.

[Oroneta](https://github.com/oroneta) was a project to coordinate swarms of drones in rescue work. Its drones needed *broadcast*, one
message that everybody receives, in places without coverage, and none of the options available did it well enough. The idea was to
build a small radio module for that, and nothing else.

A module needs a protocol, the protocol needs a network, and the same problem appears wherever devices of different makers have to
talk to each other without Internet. The small module became ARIS, the *Adaptive Radio Interchange System*: an open standard for that.

| When | What |
|---|---|
| 2022 | Oroneta needs broadcast for its drones. The idea of a module of its own is born |
| 2025–2026 | Final degree project at the Universitat Politècnica de València: design of the protocol, of the hardware, and first tests of radio modules |
| December 2026 | Version 2: protocol v3 with authentication, a network that organises itself, firmware tested in an emulator, open hardware |

## The documents

| File | What it is |
|---|---|
| [`thesis-2026.pdf`](thesis-2026.pdf) | The thesis, in Spanish, 115 pages: *ARIS Radio. Red de Comunicación para Sistemas Autónomos, IoT y Aplicaciones Espaciales*, by Zheng Lin Lei. Tutor: Juan Luis Posadas Yagüe |
| [`presentation-2026.pdf`](presentation-2026.pdf) | The slides of its defence, in Spanish |

They are kept as they were. **Do not implement ARIS from them**: they describe versions 1 and 2 of the protocol, which encrypt without
authentication and were replaced by [version 3](https://aris-radio.github.io/documentation/). What became of each idea of the thesis
is told in [`THESIS.md`](../THESIS.md).

The rights of both documents belong to their author. The licences of the code and hardware of ARIS do not cover them.
