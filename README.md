# VOYGR Prospecting plugin for Claude

Find US local businesses by city and category and build lead lists with
owners, contacts, open/closed status and hours. 16M+ US places.

The plugin adds the `prospecting` skill and connects the Prospecting MCP
server at `https://api.voygr.tech/places/mcp`. The server uses your VOYGR
account and credit balance. You sign in once in your browser and do not need
an API key.

## Install

Install VOYGR Prospecting from the Claude plugin directory, or run this in
Claude Code:

```
/plugin marketplace add voygr-tech/prospecting
/plugin install prospecting@prospecting
```

Then sign in. In Claude Code, run `/mcp`, select `plugin:prospecting:places`,
and sign in with your VOYGR account. If you have no account, sign up at
https://app.voygr.tech.

## Try it

> Find 20 independent jewelers in Austin, TX. For each, get the owner's name
> and email and whether they sell lab-grown diamonds.

Claude counts the matches for free, tells you what the import and the lookups
cost, and asks before it spends credits.

## Costs

- Counting places and reading results are free.
- Importing places into a list charges per place.
- Filling fields charges per completed lookup. A completed lookup can be
  charged even when it finds no answer. Failed lookups are free.

## Where the data comes from

Owner and key-people fields return the business contact details of named
people: name, role, business email and business phone. VOYGR collects this
information from publicly available sources, such as business websites,
public business registries and other public web pages. It also comes from
phone calls VOYGR places to the business itself and, where applicable, from
third-party data providers.

VOYGR relies on its legitimate interest in providing business-to-business
prospecting services, and holds only people's professional details.

A business owner or key person can ask VOYGR to stop returning their details
by emailing support@voygr.tech. After verifying the request, VOYGR removes
their contact details and stops returning them through Prospecting. The same
address handles requests to see or correct the information. VOYGR cannot
recall copies that customers have already exported. See the
[VOYGR privacy policy](https://voygr.tech/privacy-policy/).

## AI models

When you fill fields, VOYGR sends the place and your field request to
third-party AI models, which write the answers from the sources VOYGR finds.
These models are currently run by Google.

## Other clients

Setup for Codex, Claude Chat, ChatGPT and other MCP clients is in the
[repository README](https://github.com/voygr-tech/prospecting#readme).

## License

MIT. See [LICENSE.md](LICENSE.md).
