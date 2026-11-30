# Ethics and privacy

This portfolio uses invented customer identifiers and behaviour with public national/regional aggregates. It contains no real contact details, demographic attributes or customer records. Example.com manager identities are test fixtures. Synthetic data can still encode misleading assumptions, so it is labelled in every narrative and must not be presented as a real organisation's results.

## Privacy Act 2020

For a real deployment, minimise collection to a lawful purpose (IPP1), prefer collecting from the person (IPP2), give appropriate notices (IPP3), collect fairly (IPP4), secure access (IPP5), support access/correction (IPP6–7), check accuracy (IPP8), limit retention (IPP9) and govern reuse/disclosure (IPP10–11), overseas disclosure (IPP12) and unique identifiers (IPP13). Replace public test identities only in a private deployment. RLS is one control, not a substitute for security, consent, retention or incident procedures.

IPP3A took effect on 01/05/2026 and adds notification requirements when personal information is collected indirectly, subject to exceptions. A real enrichment or purchased-customer-data feed would need this assessment. See the [Privacy Commissioner guidance](https://www.privacy.org.nz/resources-and-learning/a-z-topics/ipp3a/) and [Privacy principles](https://www.privacy.org.nz/privacy-principles/). These are design considerations, not a claim of legal certification.

## Māori data sovereignty

Te Mana Raraunga's principles address rangatiratanga, whakapapa, whanaungatanga, kotahitanga, manaakitanga and kaitiakitanga. The project's region field is not an ethnicity proxy. We do not infer Māori identity from names, geography or purchase habits, and do not claim iwi endorsement. If Māori data or decisions affecting Māori communities were introduced, agree authority, purposes, stewardship, access, benefit and accountability with appropriate Māori partners before collection and reuse. Consult the [Te Mana Raraunga principles](https://www.temanararaunga.maori.nz/s/TMR-Maori-Data-Sovereignty-Principles-Oct-2018.pdf); adding Māori words to a dashboard alone would not implement those principles.

## Bias and responsible decisions

Card-spending benchmarks omit cash and other payments. They do not establish representative individual behaviour. Guest purchases lack persistent identity and are excluded from customer rates; their spend remains in revenue. Registered customers may differ systematically from guests. Regional totals reflect market size and simulated assignments; never use them as measures of manager effort or community worth. RFM could under-prioritise new or infrequent customers; fixed scores are rules rather than validated predictions. No demographic fairness audit is possible without lawful, suitable group data, and inventing those attributes would not fix that limitation.

Any real retention pilot needs permitted communications, contact limits, human review, a holdout and a meaningful customer-benefit assessment. Track harm as well as gross profit. Avoid automatically denying service based on RFM.

## Algorithm Charter

The [Algorithm Charter for Aotearoa New Zealand](https://www.data.govt.nz/toolkit/data-ethics/government-algorithm-transparency-and-accountability/algorithm-charter) is a government initiative. This private-retailer demonstration does not claim signatory status or a mandatory legal obligation under it. Its themes of transparency, partnership, people, data, privacy/ethics and human oversight are useful design prompts. We publish the generator, assumptions, scoring rules and limits; retain human decision-making; and invite review of decisions affecting people.

## Release boundary

Public GitHub may contain only synthetic data, licensed aggregate extracts, example identities and non-secret settings. Never add a real customer export, .env file, service credential or live manager mapping. Power BI Service Viewer-role security must be tested separately; workspace administrators and editors have broader access. Publishing and assigning real people are user actions, currently pending.
