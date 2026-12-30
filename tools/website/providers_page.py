"""Managed AI providers, read from the pinned copies through showcase/providers.py."""
from html import escape

from showcase import providers as pv
from tools.website.parts import card, cards, choices, details, markdown, table

MATRIX = "docs/design/matrix/images/01_matrix.png"
CORE = "docs/design/core/E2A_MANAGED_PROVIDERS_CORE_DESIGN.md"


def figures() -> dict[str, str]:
    """The design documents' figures: file name on this website -> address at the pinned commit. build.py copies them."""
    paths = {MATRIX, *(t["figure"] for t in pv.TIERS if t["figure"]), *(p["hld"] for p in pv.PROFILES.values())}
    return {path.rsplit("/", 1)[1]: pv.raw_url(path) for path in sorted(paths)}


def _figure(path: str, caption: str) -> str:
    address = f'./assets/figures/{path.rsplit("/", 1)[1]}'
    return (f'<figure class="sc-figure"><a href="{address}"><img loading="lazy" src="{address}" alt="{escape(caption)}"></a>'
            f"<figcaption>{escape(caption)}. Select the figure to open it at full size.</figcaption></figure>")


def provider_source(arg: str) -> str:
    src = pv.source()
    return (f'<p class="sc-small">Read from e2a-managed-providers at <a href="{pv.GH}/tree/{src["commit"]}">'
            f'{src["commit"][:7]}</a>: ten provider profiles, the Capability enum and the models × clouds matrix, pinned '
            "copies checked against that commit. Nothing on this page calls a provider. " + escape(pv.EVIDENCE) + "</p>")


def provider_coverage(arg: str) -> str:
    """Two tables of five profiles: ten columns do not fit on a laptop's screen."""
    names = list(pv.profiles())
    return "".join(table(["Kind of AI call", *(pv.profiles()[n]["short"] for n in part)],
                         [[t["name"], *(pv.coverage(t)[n] for n in part)] for t in pv.TIERS])
                   for part in (names[:5], names[5:]))


def _tier(t: dict) -> str:
    caps, profiles = pv.capabilities(), pv.profiles()
    offers = []
    for p in profiles.values():
        o = pv.offering(p, t)
        offers.append([p["label"], p["cloud"].upper(), p["pattern"], ", ".join(o["features"]) or "none: E2A's own",
                       "; ".join(f"{s}: {c}" for s, c in o["classes"].items()) or "—"])
    declared = [[f, caps[f]["group"], caps[f]["note"] or "—", sum(f in p.get("features", []) for p in profiles.values())]
                for f in t["features"]]
    figure = _figure(t["figure"], f"From the provider design series: {t['figure'].rsplit('/', 1)[1]}") if t["figure"] else ""
    return (f'<h3>{escape(t["name"])}</h3><p><strong>When a business needs it:</strong> {escape(t["question"])}</p>'
            + cards([card("E2A keeps", f'<p>{escape(t["keeps"])}</p>'),
                     card("A managed service supplies", f'<p>{escape(t["replaces"])}</p>')])
            + f'<p class="sc-small">Disposition from the <a href="{pv.pinned_url(CORE)}">core design</a>, '
              f'Sections {t["section"]}.</p>'
            + details("Each provider's offering for this kind of call",
                      table(["Provider", "Cloud", "Hosting pattern", "Managed capabilities declared",
                             "Bound classes (seam: class)"], offers)).replace("<details>", "<details open>")
            + details("The capabilities in this tier",
                      table(["Capability", "Group", "Note", "Profiles declaring it"], declared)) + figure)


def provider_tiers(arg: str) -> str:
    return choices("tier", "list", "Kind of AI call", [(t["id"], t["name"], _tier(t)) for t in pv.TIERS], first="rag")


def _profile(name: str, p: dict) -> str:
    live = f' <strong>{escape(p["live"][0])}</strong> <a href="{pv.pinned_url(p["live"][1])}">Report</a>' if "live" in p else ""
    return (f'<h3>{escape(p["label"])}</h3><p><strong>Model family:</strong> {escape(p["family"])} · <strong>Cloud:</strong> '
            f'{p["cloud"].upper()} (extends E2A\'s <code>{p.get("extends", "—")}</code> cloud profile) · '
            f'<strong>Hosting pattern:</strong> {escape(p["pattern"])}</p><p>{escape(p["description"])}</p>'
            f'<p><strong>Evidence:</strong> {escape(pv.EVIDENCE)}{live}</p>'
            f'<p><a href="{pv.pinned_url(p["doc"])}">Provider design document</a> · '
            f'<a href="{p["file"]["url"]}">Profile file <code>{name}.yaml</code></a></p>'
            "<p><strong>Kinds of AI call served by managed services</strong></p>"
            + table(["Kind of AI call", "Offering"], [[t["name"], pv.coverage(t)[name]] for t in pv.TIERS])
            + "<p><strong>Seams bound by the profile</strong></p>"
            + table(["Seam", "Class"], [[s, pv.bound_class(c)] for s, c in p["bindings"].items()])
            + _figure(p["hld"], f"High-level design: {p['label']}"))


def provider_profiles(arg: str) -> str:
    return choices("profile", "list", "Provider profile",
                   [(name, p["label"], _profile(name, p)) for name, p in pv.profiles().items()])


def provider_matrix(arg: str) -> str:
    doc = pv.pinned_url("docs/design/matrix/MODEL_CLOUD_MATRIX.md")
    return ("<p>Which model family runs on which cloud, through which hosting pattern, and how an E2A service reaches each "
            f'one. From the pinned <a href="{doc}">models × clouds matrix</a>.</p>'
            + _figure(MATRIX, "Model family × cloud")
            + markdown(pv.matrix_section("### 3.1 Every combination, with its document"))
            + "<h3>Reading the matrix</h3>" + markdown(pv.matrix_section("### 3.2 Reading the matrix"))
            + "<h3>What each cloud contributes around the model</h3>"
            + markdown(pv.matrix_section("## 5. What each cloud contributes around the model")))


def provider_decisions(arg: str) -> str:
    def rows(items):
        return table(list(items[0]), [list(i.values()) for i in items])
    return (rows(pv.DISPOSITIONS) + "<h3>Evidence labels used in the provider documents</h3>" + rows(pv.DOCUMENT_LABELS)
            + f'<p class="sc-small">From the <a href="{pv.pinned_url(CORE)}">core design</a>, Sections 1.3, 2.2 and 2.3.</p>')


COMPONENTS = {f.__name__: f for f in (provider_source, provider_coverage, provider_tiers, provider_profiles,
                                      provider_matrix, provider_decisions)}
