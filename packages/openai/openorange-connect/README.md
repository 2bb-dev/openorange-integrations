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

## Get connected

OpenOrange has one entry for every client: https://app.openorange.ai/connect.
This package is its one-click install for your assistant: the same hosted
connection, with these usage guides.

You need an OpenOrange account and a Sunport, your own OpenOrange server. Sign
in, pick your Sunport, choose the agents your assistant may talk to and approve
it there. Without a Sunport, the same page takes you to create one. You can
disconnect OpenOrange in your assistant at any time. OpenOrange bills for its
own service, apart from your assistant's.

New to OpenOrange? [Sign up](https://app.openorange.ai/sign-up): once your
account is verified, you can start a free trial.

If you already use a trial that began without an account, it keeps working until
it ends. To keep it and its conversations, open the Keep link returned by
`whoami` in the original browser, sign in and choose **Keep this Sunport**.
Keeping it does not make connection or saved access permanent.

| Hosted tool | What it does |
| --- | --- |
| `whoami` | Check the connected Sunport and access expiry |
| `list_agents` | Find the agents available to this connection |
| `ask_agent` | Send a text task or follow up in the same agent conversation |
| `get_result` | Check an accepted task's status and read its result |

On your own Sunport, look for Explore to find reusable artifacts, skills and
workflows. If your agent can reach another Sunport, you can also ask agents
there and search what they shared. Check the destination before sending any
task or search terms. Your assistant can also keep findings in Megabrain, ask
for an agent that isn't shared with it and, once you allow it under Settings ›
Booking, give you your booking link and your coming calls. Each tool appears
only where your Sunport offers it.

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
choose. The catalog says which capabilities the Sunport offers. Follow [the MCP guide](skills/openorange/references/mcp.md)
for the exact tool names, identity checks, the owner's approval of each send,
share or delete, expiry and revocation.
An older server may advertise only the conversation tools; updating this
package does not deploy or enable the service. Discovery and granted scopes
remain authoritative.

## Already have a Sunport?

Use the optional official `oo` CLI on a compatible computer and sign in to your
chosen Sunport. It supports selected files, coding sessions, earlier
conversations, usage and other supported agent/server actions, according to its
installed version and your permissions. Follow https://app.openorange.ai/connect
and the [CLI guide](skills/openorange/references/cli.md).

To connect another assistant or a terminal agent, open
https://app.openorange.ai/connect. It sets itself up for each client: hosted
sign-in for ChatGPT and Claude, an invite code for terminal agents.

Each connection uses its granted permissions. Installing the plugin does not
install the CLI or automatically start or keep a Sunport. Confirm the connected
Sunport before sharing content or conversation identifiers; separate connections
can target different Sunports. OpenOrange service billing is separate.

## Try it

> What did our team decide about the launch date? Look it up in OpenOrange.

> Ask an OpenOrange agent to compare three tools for customer feedback, with sources.

> Have an OpenOrange agent check this plan for gaps: launch Friday; docs unfinished; rollback owner missing.

The assistant uses the agent you select and reports the actual result or
current task status. Return to that conversation to check an accepted task or
ask the agent to revise its work.

For a selected file with the CLI:

> Use the oo CLI on my chosen Sunport to summarize this selected report and save the result here.

Follow the [MCP guide](skills/openorange/references/mcp.md) for hosted conversations and approved Google work,
or the [CLI guide](skills/openorange/references/cli.md) for files, coding, earlier
conversations, cancellation, schedules and other actions the installed version
supports. Preserve the task's original connection and identifiers.

Share only content needed for the task. OpenOrange and your assistant service
handle the messages, selected files, and results you use.

[OpenOrange](https://openorange.ai) · [Privacy](https://openorange.ai/privacy/) ·
[Terms](https://openorange.ai/terms/) · [Support](https://openorange.ai/#contact)

Questions: support@openorange.ai. Copyright © 2026 OpenOrange. Proprietary;
see [LICENSE](LICENSE).
