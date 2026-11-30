# Home Assistant apps

[![Add the repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Frandybb%2Fha-apps)

Apps for Home Assistant OS and Supervised. Add the repository in
Settings → Apps → App store → ⋮ → Repositories:
`https://github.com/randybb/ha-apps`

| App | Description |
|---|---|
| [Labelburg](labelburg) | Design and print labels with [Labelburg](https://github.com/DL6ER/labelburg) |
| [can2mqtt](can2mqtt) | [can2mqtt](https://github.com/mrk-its/can2mqtt) gateway that brings its socketcan channel up |

New Labelburg releases go into the app by themselves once its
[smoke test](tests/labelburg_smoke.py) passes, see
[Update](.github/workflows/update.yml).
