# Scene recipes (sample deck: fictional company ACME, 16 scenes)

Grep `id="sN"` in `reference-scenes.html` and the `/* SN … */` block in `reference-scene.css`.

| Source slide type | Copy | What it does |
|---|---|---|
| Title / cover | s0 | Big title `rise`, growing line, logo, pulsing orb with SVG rings + floating mark |
| Company facts + KPIs + awards | s1 | Hero sentence, giant `cnt` count-up numbers, highlight pill `pop`, cream fact panel with rows, badge grid |
| Timeline / history (3 eras) | s2 | Horizontal gradient line `growX`, nodes `pop`, three gradient cards rising, last card highlighted |
| Product/feature matrix | s3 | 6-column module boxes (icon + name + dotted bullets), wide gradient band for AI/agent chips, dark data-foundation bar with cells |
| Statistic / "x of 100" | s4 | 10×10 dot matrix `pop` with highlighted share, two stat cards with SVG donuts (`dn` stroke animation), "BUT" arrow |
| Architecture / layered platform | s5 | Left inputs → centre 3-layer stack (coloured layers, cards) → right outputs |
| Before: fragmented/legacy | s6 | `.flowS` sources left, grey dashed hub centre, red tag labels on wires (SVG `wires`), right problem panels |
| After: unified | s7 | Same layout as s6 with colour, spinning dashed ring, animated flowing dashed wires (`.flowl`), gradient right panels |
| Vision / org map of agents | s8 | Person and AI at the top → department headers → agent cards (`.ag`, `.ag.hot`), vertical label, base bar |
| Screenshots side by side | s9 | Two columns with a label chip and screenshot frames (`.mock` placeholder), central mark joined by lines |
| Chat prompt → result document | s10 | Typed prompt box with caret + send button, mini platform diagram, floating result cards (`.mockdoc`) |
| Integration / org diagram | s11 | Big cream rounded container, dark inner panel, sage boxes/teams with icons |
| 4 strengths / pillars | s12 | 4 cards (icon, EN + JP title, description), triangles, dark root bar with shine sweep |
| Process / support phases | s13 | 7-step chevron bar, people with roles, columns with bullets, support strip with SLA count-ups |
| Next step / CTA | s14 | Full-bleed brand gradient, diagonal streak polygons, large message, white logo |
| Thank you | s15 | Dark radial background, huge "Thank you" `zoom`, gradient line, logo; scene gets `data-close` → 3D word fly-through |

Timing used: opening 6.5 s, simple 7.5-8.5 s, dense diagrams 9-11 s, CTA 6.5 s, Thank you 7 s. Total ≈ 2.2 min for 16 scenes.
