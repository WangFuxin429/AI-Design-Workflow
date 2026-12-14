# Scope and dependencies

The [MIT license](LICENSE) covers only original code, instructions,
documentation, rules and example generator contributions to the extent the
contributors have the right to grant those permissions. The license form
follows the [OSI text](https://opensource.org/license/mit).

No third-party packages, bundled templates, photos, fonts, real client
materials or generated decks are distributed as part of this source tree.
The example generator uses the default presentation provided by python-pptx
at runtime. No rights to that template, third-party marks, external files,
user inputs or derivative exports are granted by the project.

Runtime packages are installed separately. License identifiers below are
from release metadata; consult upstream terms, including bundled libraries,
before redistributing any dependencies.

| Package | License |
| --- | --- |
| [Pillow 13.0.0](https://pypi.org/project/pillow/13.0.0/) | MIT-CMU |
| [python-pptx 1.0.2](https://pypi.org/project/python-pptx/1.0.2/) | MIT |
| [lxml 6.2.1](https://pypi.org/project/lxml/6.2.1/) | BSD-3-Clause |
| [typing-extensions 4.16.0](https://pypi.org/project/typing-extensions/4.16.0/) | PSF-2.0 |
| [XlsxWriter 3.3.6](https://pypi.org/project/XlsxWriter/3.3.6/) | BSD-2-Clause |

CI references [checkout](https://github.com/actions/checkout) and
[setup-python](https://github.com/actions/setup-python) by commit.
Their code is not included in the project.
