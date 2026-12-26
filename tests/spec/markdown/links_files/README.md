# Start here

See [the guide](docs/guide.md) and [its end](docs/guide.md#the-end).
<!--                   ^ def: docs/guide.md:1 -->

Now [the end](docs/guide.md#the-end).
<!--                 ^ def: docs/guide.md:5 -->

- [gone](docs/gone.md) <!-- ERROR no such file -->
- ![gone](pic.png) <!-- ERROR no such file -->
- [no such part](docs/guide.md#middle) <!-- ERROR no such heading -->
- [web](https://example.com/gone.md), [mail](mailto:a@example.com), [page](docs/guide), [root](/gone.md)
- [template]({{ base }}/gone.md), [line](docs/guide.md#L3), [spaces](docs/a%20b.md), [angle](<docs/a b.md>)
- [an issue](../../issues), [up](../../../elsewhere/x.md)

<img src="docs/gone.svg"> <!-- ERROR no such file -->

`[code](gone.md)` and

```md
[code](gone.md)
```
