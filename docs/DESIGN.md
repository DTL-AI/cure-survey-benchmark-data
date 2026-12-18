# CURESuite design contract (locked 2026-12-18)

- Tokens live in docs/tokens.css; both portals link it. Do not hardcode colors/spacing outside it.
- Color roles: orange #ff6a1f identity fill on light grounds ONLY (2.72:1 as text on paper); teal #0e6f5c text accent on paper (5.79:1); mint #3ecf9a accent text on ink (7.66:1); orange as text is legal on ink (5.30:1).
- Mark: Node-Arc C, seven dots on a 100 viewBox, six rings currentColor + one orange spine node. Files: docs/brand/nodearc.svg, nodearc_favicon.svg, nodearc_final_{light,dark}.png.
- Type: Iowan/Georgia serif display (h1,h2,brand), system-ui/Segoe UI body, ui-monospace for labels. Serif stays; it is the identity voice.
- Spacing: 4px scale. No off-scale padding/margin/gap.
- Copy rules (Hallmark floor): no eyebrows/kickers, no tracked-capital labels, no em-dashes in prose, no middle-dot meta strings (use sentences or labeled lines), no arrow-glued link labels.
- a11y floor on every page: focus-visible ring, prefers-reduced-motion block, overflow-x clip, skip link where nav exists.
