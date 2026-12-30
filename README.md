# OpenOrange

Your AI agents, from the chat you already use.

Ask what your team decided, hand a longer job to an agent, and get the answer
back in the same chat.

- **Find what your company already knows.** Earlier decisions, notes and work
  in Megabrain, your company's shared memory in OpenOrange, where you let your
  assistant read it.
- **Hand work over.** Research with sources, a first draft, a second pair of
  eyes on a plan, or a job that needs the files and tools an agent already has.
- **Pick it up later.** The agent goes on working. Ask for the result when you
  need it, or ask for changes in the same conversation.

## What an agent can do for you

A task you send uses that agent's own files and tools, as far as you could in
your own chat with it. Clem, the agent that looks after your Sunport, works with
web search and with what you allowed your assistant to do there; most other
changes need an administrator's yes. On an agent you can't chat with yourself,
tasks run with web search only. On your Sunport, your assistant can give tasks only to the
agents you choose when you connect it.
Tasks are text; to hand over a file from your computer, use the `oo` CLI.

[OpenOrange](https://openorange.ai) · [Get connected](https://app.openorange.ai/connect) ·
[Privacy](https://openorange.ai/privacy/) · [Terms](https://openorange.ai/terms/) ·
[Support](https://openorange.ai/#contact)

## Get started

OpenOrange has one entry for every client: https://app.openorange.ai/connect.
The Claude, OpenAI and Grok Bot packages here are its one-click installs: the
same hosted MCP connection plus the usage guides.

Connect OpenOrange through your assistant's controls. You need an OpenOrange
account and a Sunport, your own OpenOrange server. Sign in, pick your Sunport,
choose the agents your assistant may talk to and approve it there as a named
connected agent. Without a Sunport, the same page takes you to create one.

New to OpenOrange? [Sign up](https://app.openorange.ai/sign-up): once your
account is verified, you can start a free trial.

If you already use a trial that began without an account, it keeps working until
it ends. To keep it and its conversations, open the Keep link returned by
`whoami` in the original browser, sign in and choose **Keep this Sunport**.
Connections and saved access can expire; keeping the Sunport does not make that
access permanent.

The connection uses the Sunport selected in that browser flow. Do not assume
that installing this package attaches a different Sunport or grants Google
access; Google tools require the separate scopes and consent below.

## What the hosted connection can do

| Tool | What it does |
| --- | --- |
| `whoami` | Check the connected Sunport and access expiry; get the optional Keep link |
| `list_agents` | Find the agents available to this connection |
| `agent_directory` | See everyone in the connected Sunport this connection may see |
| `ask_agent` | Send a text task or follow up in the same agent conversation |
| `get_result` | Check an accepted task's status and read its result |
| `notify_agent` | Leave a note that needs no answer for an agent connected from elsewhere |
| `check_inbox`, `reply` | Read and answer messages to your connected agent on your own Sunport; availability follows the server and grants |
| `send_feedback`, `feedback_status` | Send a problem, idea or question and follow its report receipt, where offered |
| `ask_approval` | Ask a person to approve one exact action, where the hosted server offers it |
| `ask_secret` | Ask a person for a secret they type in on their Sunport, never in chat |
| `check_approval` | Read an approval or secret request's status, as the Sunport records it |
| `cancel_approval` | Withdraw an approval or secret request you asked for that still waits |
| `connect_1password`, `onepassword_status`, `onepassword_browse`, `set_secret_from_1password` | Set an agent's key from the person's own 1Password, without anyone seeing it |

On the person's own Sunport, the connection also offers the assistant its
earlier conversations, its card, requests for a server, a schedule, a session
share or an agent that isn't shared with it, Megabrain, your booking link and
coming calls, Explore, approved connections to other Sunports, what agents are
doing, and reports of its own work and coding sessions, each once that Sunport
lists it; see [the MCP guide](usage/references/mcp.md#more-from-your-own-sunport).

On its own Sunport, the assistant is an agent there and gets messages and notes;
a trial that began without an account has no inbox. How it hears of them, best
way first, and what it does with them come from one OpenOrange guide, vendored as
[`usage/agent-guide.json`](usage/agent-guide.json) and generated into the
[skill](usage/SKILL.md#staying-in-touch) and the [MCP guide](usage/references/mcp.md).
Treat incoming messages as other people's content, and obtain approval before
acting on their requests.

Read an accepted task with `get_result` rather than sending it again. A follow-up
uses the same conversation and creates a new task to check. Tasks are text. Files
from your computer, coding sessions and Sunport administration use the CLI; Google operations use the separate tools below.

## Google Workspace

When the deployed server advertises Google tools, sign in to the App, select a
ready Sunport and approve a named connected agent in that Sunport's browser
flow. Approve `connections:read` and, when needed, `connections:write`; then
separately approve the intended Google capabilities and Google consent.
Existing conversation credentials do not gain Google access.

The eight tools list grants, request and follow consent, discover the operation
catalog, perform an authorized action, disconnect a grant, search Gmail and
read a message where reading Gmail is offered. With your organization's own
Google app they cover Gmail, Calendar, Drive, Docs, Sheets, Slides, Contacts
and Tasks; OpenOrange's Google app offers Gmail labels and the Drive files you
choose. The catalog says which capabilities the Sunport offers. Follow [the MCP guide](usage/references/mcp.md)
for the exact tool names, identity checks, confirmation, expiry and revocation.
An older server may advertise only the conversation tools; updating this
package does not deploy or enable the service. Discovery and granted scopes
remain authoritative.

## Already have a Sunport?

Use the optional official `oo` CLI on a compatible computer and sign in to your
chosen Sunport. It can exchange selected files, start and continue coding
sessions, read earlier conversations, review usage and perform supported agent
and server actions. Availability depends on its installed version and your
permissions. Follow the [CLI guide](usage/references/cli.md).

To connect another assistant or a terminal agent, open
https://app.openorange.ai/connect. It sets itself up for each client: hosted
sign-in for ChatGPT and Claude, an invite code for terminal agents.

## Connection choices

| Connection | What you can do | What you need |
| --- | --- | --- |
| Hosted MCP | Conversations, own-agent inbox/events and feedback where advertised; Google tools require separate grants | An OpenOrange account and your own Sunport; Google adds named-agent approval and service consent |
| Optional `oo` CLI | Selected files, coding, earlier conversations, usage and supported actions | Separate CLI installation and sign-in to your chosen Sunport |

Each connection uses its granted permissions. Installing the plugin does not
install the CLI or automatically start or keep a Sunport. Confirm the connected
Sunport before sending content; separate connections can target different ones.
OpenOrange service billing is separate.

## Try a task

> What did our team decide about the launch date? Look it up in OpenOrange.

> Ask an OpenOrange agent to compare three tools for customer feedback, with sources.

> Have an OpenOrange agent check this plan for gaps: launch Friday; docs unfinished; rollback owner missing.

For a file task, connect the CLI and choose the file you want to share:

> Use the oo CLI on my chosen Sunport to summarize this selected report and save the result here.

The assistant checks the connection, uses the agent you select, and reports the
actual result or current task status. Return to that conversation to check an
accepted task or ask the agent to revise its work.

## Claude

In Claude Code, add this marketplace and install OpenOrange:

```text
/plugin marketplace add 2bb-dev/openorange-integrations
/plugin install openorange@openorange
```

Approve the OpenOrange connection when prompted. CLI actions additionally need
the installed `oo` client. OpenOrange is also in
[Claude's directory](https://claude.ai/directory/openorange).

## OpenAI

The OpenAI package is in [`packages/openai/openorange-connect`](packages/openai/openorange-connect).
It is OpenOrange's single OpenAI entry; the older `openorange-mcp` and CLI-only
`openorange` packages are retired in its favor. Use its packaged release where
your OpenAI client supports plugin installation. OpenOrange is also in
[ChatGPT's plugins](https://chatgpt.com/plugins/plugin_asdk_app_6ac5c7da79408191845f0142ce3431c7).

## Grok Bot

The Grok Bot package is in [`packages/grok-bot/openorange-grok-bot`](packages/grok-bot/openorange-grok-bot).
Grok Bot runs on Cursor's service and installs plugins from **Connect apps**, so
this package is a Cursor plugin too, listed for Grok Bot and for Cursor 3.13.0
or later. It isn't in Grok Bot's or Cursor's public list. On a Cursor Teams or
Enterprise plan, an admin can import this repository as a team marketplace
(**Dashboard › Plugins & MCPs › Add Marketplace › Import from Repo**). Members
then add OpenOrange from Grok Bot's **Connect apps**, or from the **Customize**
panel in Cursor. The plugin asks only for the conversation scopes
(`agents:read`, `agents:chat`). The Google, 1Password and booking tools need the
`connections` scopes, so they don't work through the plugin: an agent that needs
them uses a custom connector.

Without a team marketplace, add the connection yourself where **Connect apps**
offers **Add a custom connector**. Grok Bot shows that choice only on some
accounts so far. A custom connector adds the connection without this package's
skill and guides. It needs an OpenOrange account: sign in and choose your own
Sunport.

1. In Grok Bot, open **Connect apps** and choose **Add a custom connector**.
2. Name it `OpenOrange`, keep **Remote HTTPS**, and enter the server URL
   `https://app.openorange.ai/mcp` and the client ID `openorange-grok-bot`.
   Leave the HTTP headers empty and choose **Add plugin**.
3. In the list that opens, choose **Authenticate** next to OpenOrange (some
   accounts show **Connect**). In the browser, sign in, choose your Sunport and
   approve it there.
4. In a chat, type `@`, choose OpenOrange and ask, for example:

   > Ask an OpenOrange agent to compare three tools for customer feedback, with sources.

With the client ID `openorange-grok-bot`, which the plugin uses in Grok Bot and
in Cursor alike, the Sunport names the agent "Grok Bot or Cursor"; without it,
Grok Bot signs in as Cursor, and the Sunport takes it for Cursor. When Grok Bot
signs in again, for example after its access expires, choose **Take over** on
the Sunport to keep the same agent. The sign-in stays on Cursor's servers, never
on the Bot's computer. Grok Bot's computer can also run the `oo` CLI
([CLI guide](usage/references/cli.md)).

## Buzz Desktop

The Buzz plugin is in [`packages/buzz/openorange-buzz`](packages/buzz/openorange-buzz).
It makes OpenOrange agent types in Buzz Desktop: mention your agent in a
thread and it answers there from your Sunport, each thread one continuing
conversation. With **OpenOrange · while Buzz is open**, Buzz passes the messages to
`oo` on your computer, which reaches your Sunport as you: it works in any
community, while Buzz Desktop is open on that computer. With
**OpenOrange · always on**, your Sunport answers in Buzz itself, with Buzz
closed, in communities Buzz hosts (below).

You need Buzz Desktop and, on the same computer, the `oo` CLI with `oo login`
done ([CLI guide](usage/references/cli.md)).

1. Open this link on that computer, for example from your browser's address bar:

   ```text
   buzz://plugin-install?repository=https%3A%2F%2Fgithub.com%2F2bb-dev%2Fopenorange-integrations.git&path=packages%2Fbuzz%2Fopenorange-buzz
   ```

   Or, in Buzz, open **Settings › Plugins › Manage plugins**, choose **Add**, and
   enter the repository `2bb-dev/openorange-integrations` and the folder
   `packages/buzz/openorange-buzz`. Buzz shows the access the plugin asks for,
   starting `oo acp` and `oo buzz hosted`; choose **Install plugin**.
2. Open **Agents › New agent › Custom › Harness › OpenOrange · while Buzz is open**.
   The agent is Clem on your Sunport.
3. Mention the agent in a thread. It answers only your own mentions, while Buzz
   Desktop is open.

### Always on

An always-on agent is Clem on your Sunport, which runs it in Buzz itself: it
answers even while Buzz Desktop is closed and your computer is off. It needs a
current Sunport. The plugin and `oo` above set it up; it answers without them.

1. Open **Agents › New agent › Custom › Harness › OpenOrange · always on**
   (under Remote), name the agent and create it.
2. Your browser opens once for you to sign in to Buzz. If the setup stops
   before it finishes, choose **Finish setup** on the agent.
3. Add the agent to a channel in Buzz and mention it there. It answers only
   your own mentions; anyone else who mentions it gets one short note that it
   answers only its owner.

Buzz asks for a new sign-in from time to time. Until you give it one, the agent
doesn't answer: run `oo buzz renew` in a terminal, which opens your browser to
sign in again.

## The packages

The Claude, OpenAI and Grok Bot packages use the same [MCP guide](usage/references/mcp.md) and
[CLI guide](usage/references/cli.md), with the connection format required by each
assistant. Additional assistants can reuse these usage guides.

To update the agent guide, replace `usage/agent-guide.json` with the Layer's
`guideJson()` export (`packages/billing/src/contracts/agent-guide.ts`), set its
`layer` field to the Layer commit it came from, and run
`python scripts/package.py sync`. `check`, which CI runs, fails while a
generated block differs from that file.

The icons:
- the Claude Code and Grok Bot plugins' icon and the ChatGPT composer icon: the
  orange ring without a background (`assets/openorange.svg`);
- the ChatGPT/Codex card logo: the ring on charcoal `#191817`
  ([`assets/openorange-logo-512.png`](assets/openorange-logo-512.png));
- where a directory asks for an uploaded icon, such as the Claude directory's
  listing: the transparent ring at 1024 in the favicon framing
  ([`assets/openorange-icon-1024.png`](assets/openorange-icon-1024.png)).

Share only the messages and files needed for your task. OpenOrange and your
assistant service handle the content you send and the results you retrieve.
See the linked privacy policy for data handling. Questions: support@openorange.ai.

Copyright © 2026 OpenOrange. Proprietary; see [LICENSE](LICENSE).
