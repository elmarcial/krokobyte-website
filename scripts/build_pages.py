#!/usr/bin/env python3
"""Generate the static Krokobyte site. The HTML in the repo root is the deploy output."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://krokobyte.com"
DATE_ISO = "2026-12-16"
DATE_LABEL = "December 2026"

LOGO = """<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false">
  <rect width="32" height="32" rx="7" fill="#F4F1E8"/>
  <path fill="#123524" fill-rule="evenodd" d="M3.4 21.2C6.2 18.4 8.6 17.4 11 17.4L12.6 14.6 14.4 17.4 16.2 13.8 18.2 17.2 19.6 16.2C21.6 14.2 25 14.3 27.2 16.2L29.7 17.3 29.7 19.5 26.8 20.2 25.4 22.8 23.2 20.2 21.4 22.8 19.2 20.2 12.2 20.8C8 21.6 5.2 22.2 3.4 21.2ZM24.4 16.7m-1.35 0a1.35 1.35 0 1 0 2.7 0 1.35 1.35 0 1 0-2.7 0ZM28.2 18.2m-.65 0a.65.65 0 1 0 1.3 0 .65.65 0 1 0-1.3 0Z"/>
</svg>"""

DISCLOSURE = (
    '<aside class="disclosure"><p><strong>Affiliate disclosure.</strong> '
    "If you use a Visit link on this page, Krokobyte may earn a commission. "
    'You do not pay extra. <a href="/disclosure/">Read the full disclosure</a>.</p></aside>'
)

NAV = [
    ("/", "Home"),
    ("/categories/field-service/", "Job tools"),
    ("/categories/estimating/", "Estimating"),
    ("/categories/crm/", "CRM"),
    ("/starter-kit/", "Starter kit"),
    ("/about/", "About"),
]


def attr(value: str) -> str:
    return html.escape(value, quote=True)


def format_text(text: str) -> str:
    escaped = html.escape(text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)


def anchor(href: str, label: str) -> str:
    safe = format_text(label)
    hidden = '<span class="visually-hidden"> (opens in a new tab)</span>'
    if href.startswith("/go/"):
        return (
            f'<a href="{attr(href)}" rel="sponsored nofollow noopener" target="_blank">'
            f"{safe}{hidden}</a>"
        )
    if href.startswith("/") or href.startswith("#") or href.startswith("mailto:"):
        return f'<a href="{attr(href)}">{safe}</a>'
    rel = "noopener" if "mbsandcompany.com" in href else "nofollow noopener"
    return (
        f'<a href="{attr(href)}" rel="{rel}" target="_blank">{safe}{hidden}</a>'
    )


def rich(text: str) -> str:
    pattern = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    out = []
    pos = 0
    for match in pattern.finditer(text):
        out.append(format_text(text[pos : match.start()]))
        out.append(anchor(match.group(2), match.group(1)))
        pos = match.end()
    out.append(format_text(text[pos:]))
    return "".join(out)


def paras(lines: list[str]) -> str:
    return "\n".join(f"<p>{rich(line)}</p>" for line in lines)


def bullets(lines: list[str]) -> str:
    items = "\n".join(f"  <li>{rich(line)}</li>" for line in lines)
    return f"<ul>\n{items}\n</ul>"


def visit(slug: str, name: str) -> str:
    return (
        f'<a class="button" href="/go/{slug}" rel="sponsored nofollow noopener" target="_blank">'
        f"Visit {html.escape(name)}"
        f'<span class="visually-hidden"> (opens in a new tab)</span></a>'
    )


def ld(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    return f'<script type="application/ld+json">\n{payload}\n</script>'


def crumbs(items: list[tuple[str, str]]) -> str:
    parts = ['<nav class="crumbs" aria-label="Breadcrumb"><ol>']
    for href, label in items[:-1]:
        parts.append(f"<li><a href=\"{attr(href)}\">{html.escape(label)}</a></li>")
    parts.append(f'<li aria-current="page">{html.escape(items[-1][1])}</li>')
    parts.append("</ol></nav>")
    return "\n".join(parts)


def breadcrumb_ld(items: list[tuple[str, str]]) -> dict:
    elements = []
    for index, (href, label) in enumerate(items, start=1):
        elements.append(
            {
                "@type": "ListItem",
                "position": index,
                "name": label,
                "item": SITE + href if href != "/" else SITE + "/",
            }
        )
    return {"@type": "BreadcrumbList", "itemListElement": elements}


TOOLS = [
    {
        "slug": "handoff",
        "name": "Handoff",
        "site": "https://www.handoff.ai/",
        "os": "Web, mobile",
        "free": False,
        "cats": ["estimating", "ai-helpers"],
        "summary": "An AI assistant that drafts residential estimates from a scope, photos, or a voice note. You review the lines before a homeowner sees them.",
        "description": "Handoff drafts residential estimates from notes, photos, or a scope. You still review every line. What it covers, who it fits, and how pricing is published.",
        "does": [
            "Handoff is an AI assistant for residential builders and remodelers. You type a scope, send a voice note, or add photos or a plan, and it drafts a line-item estimate using your catalogs, rates, and markup.",
            "The draft is supposed to stop with you. Handoff can turn a reviewed estimate into a proposal. On higher plans the same job can continue into a schedule, a budget, change orders, and invoices. The company says QuickBooks Online can sync estimates, invoices, and payments.",
        ],
        "who": [
            "A remodeler or small home builder who loses evenings writing estimates. Trade contractors who price residential work. A weak fit for commercial-only contractors. Handoff says that work is outside the product.",
        ],
        "pros": [
            "It starts from notes, photos, and voice, which is how a walkthrough actually gets captured.",
            "Your prices and markup are meant to carry from one job to the next.",
            "The estimate can become the proposal, so you are not retyping the scope.",
            "A person is supposed to approve the draft before a homeowner sees a proposal or an invoice.",
        ],
        "cons": [
            "A draft is not a bid. Someone who knows the job still has to read every line.",
            "It is aimed at residential work, not a commercial-only shop.",
            "Schedule, budget, and full-plan takeoff sit on higher plans. Read which plan you are buying.",
            "Handoff says the product launched in 2025, so the track record is shorter than older construction suites.",
        ],
        "pricing": [
            "Handoff publishes Flex, Pro, and Scale plans. In December 2026 its site listed Flex from $119 a month when billed annually, for two users, with a higher price if you pay month to month. Treat that as a snapshot.",
            "Check current pricing before you buy, and confirm which plan includes the schedule and invoicing if you need them.",
        ],
        "fits": [
            "Use it when writing the estimate is the bottleneck. If you also need crew time cards, daily logs, and a full job file, look at [Contractor Foreman](/tools/contractor-foreman/) beside it, and decide which system is the record. If the customer needs to see a drawing, look at [ArcSite](/tools/arcsite/) instead of adding both on day one.",
        ],
        "related": ["arcsite", "contractor-foreman", "rosie"],
    },
    {
        "slug": "contractor-foreman",
        "name": "Contractor Foreman",
        "site": "https://contractorforeman.com/",
        "os": "Web, iOS, Android",
        "free": False,
        "cats": ["field-service", "estimating"],
        "summary": "Construction software for estimates, schedules, daily logs, time cards, change orders, and invoices, on the phone and at a desk.",
        "description": "Contractor Foreman keeps estimates, schedules, daily logs, and invoices on the same job. Notes for small contractors, including where it is more tool than you need.",
        "does": [
            "Contractor Foreman is construction management software for small and midsize contractors, residential and commercial. Estimates, schedules, daily logs, time cards, change orders, purchase orders, invoices, service tickets, and a client portal live on the job.",
            "There is a phone app, so the record is not stuck on an office computer. The company lists accounting connections that include QuickBooks. The menu is wide on purpose: safety meetings, forms, documents, and crew scheduling are in the same product.",
        ],
        "who": [
            "A contractor moving off spreadsheets and text-message schedules. Shops that run projects, including multi-day trade work, rather than a day of short service calls. A solo handyman who only needs a quote and a calendar may never open most of it.",
        ],
        "pros": [
            "The modules match construction: logs, change orders, subs, and invoices on the job.",
            "Phone and computer, so the crew can see the same file.",
            "Estimating and getting paid are not a second piece of software.",
            "The company advertises plans that include unlimited projects rather than a fee per job. Confirm that on the current plan.",
        ],
        "cons": [
            "The menu is wide. A two-person paint crew can get lost in modules they will not use.",
            "Cost codes, templates, and permissions are real setup, not a Saturday checkbox.",
            "It will not replace a dedicated email tool or an answering service.",
            "If your week is service visits, [Jobber](https://www.getjobber.com/) or [Housecall Pro](https://www.housecallpro.com/) may be the simpler operations tool. Those two are not affiliate links.",
        ],
        "pricing": [
            "Contractor Foreman advertises plans starting at $49 a month. What each plan includes can change. Check current pricing, and ask what you lose on the entry plan before you compare it with a cheaper-looking calendar app.",
        ],
        "fits": [
            "This is the job file in the [starter kit](/starter-kit/) for a project-based crew. Pair it with [Handoff](/tools/handoff/) or [ArcSite](/tools/arcsite/) only if estimating is still the gap after the job file exists. Do not also buy [monday.com](/tools/monday/) on day one unless the board shows something the job file cannot.",
        ],
        "related": ["handoff", "arcsite", "monday"],
    },
    {
        "slug": "arcsite",
        "name": "ArcSite",
        "site": "https://www.arcsite.com/",
        "os": "Web, mobile",
        "free": False,
        "cats": ["estimating"],
        "summary": "Draw the job on a phone or tablet, build the material list from the drawing, and turn that into a proposal the customer can sign.",
        "description": "ArcSite is drawing and estimating for contractors who sell from a picture of the work. Who it fits, what setup it takes, and why you should check the plan.",
        "does": [
            "ArcSite is drawing and estimating software. You sketch the job on a phone or tablet, to scale. Products you place on the drawing build a bill of materials, and that list can become a proposal the customer signs. ArcSite can also take a payment.",
            "You can start from a blank page, a PDF plan, or a photo of the site. The app is built to keep working when the signal drops and sync when you are back online. Trade shape libraries exist so you are not drawing generic boxes. On supported phones and tablets you can start from a room scan. Check your device before you count on that.",
        ],
        "who": [
            "Fence, concrete, flooring, kitchen and bath, landscaping, and other trades where the drawing is the scope the customer needs to see. Less useful if you price from the truck by the hour and never show a plan.",
        ],
        "pros": [
            "The drawing, the quantities, and the proposal stay tied together.",
            "It is meant to be used on site, including when you have no signal.",
            "A shared catalog keeps two estimators from pricing the same job two different ways.",
            "Proposals can offer more than one option, so you are not redrawing the job for a good-better-better conversation.",
        ],
        "cons": [
            "If you will not draw, you will not get the benefit.",
            "The catalog has to be set up before the quotes look like your company.",
            "It is not your accounting system, and it is not your CRM.",
            "Do not assume the entry plan includes proposals and payments. Ask.",
        ],
        "pricing": [
            "ArcSite sells drawing and estimating as a subscription. Check current pricing, and ask which plan includes proposals and payments. Budget time to load your own products and prices. That setup is what makes the quotes consistent.",
        ],
        "fits": [
            "Pick ArcSite when the sale depends on a drawing. Pick [Handoff](/tools/handoff/) when you want a written estimate from notes and photos and you will review the lines. Most small crews do not need both at the start. The signed job still needs a home, which is often [Contractor Foreman](/tools/contractor-foreman/) or a field-service app.",
        ],
        "related": ["handoff", "contractor-foreman"],
    },
    {
        "slug": "hubspot",
        "name": "HubSpot",
        "site": "https://www.hubspot.com/",
        "os": "Web",
        "free": True,
        "cats": ["crm"],
        "summary": "A CRM for contacts, deals, email, and forms, with free tools and paid hubs you can turn on later. It does not run the job.",
        "description": "HubSpot is a general CRM with free tools and paid hubs. How it fits a small contractor, where the bill grows, and what it will not do on the job.",
        "does": [
            "HubSpot is a CRM. Contacts, companies, and deals sit in a pipeline, with email and forms around them. Free CRM tools exist. Paid hubs add marketing, sales sequences, service tickets, and more. It is a general business platform, not construction software.",
            "A form on your website can create a contact. Reporting gets more serious as you pay. You can run a lot of the front office here. You can also click into a product you do not need.",
        ],
        "who": [
            "An owner who wants leads, follow-up, and a website form in one place, and who might add email campaigns later. A poor fit if the real problem is scheduling crews or pricing a remodel.",
        ],
        "pros": [
            "You can start on the free tools with live leads, before you pay.",
            "Forms, contacts, and deals can live in one login.",
            "There is room to add marketing later without moving the database.",
            "The help library is large if you are setting it up yourself.",
        ],
        "cons": [
            "Paid hubs are easy to turn on. Read the invoice before you treat HubSpot as the cheap option.",
            "A crew of three will not use most of the screens.",
            "A deal is not a job cost. The work still needs a construction tool.",
            "Pipelines, properties, and users take a patient afternoon, and then some maintenance.",
        ],
        "pricing": [
            "HubSpot publishes free CRM tools and charges for its paid hubs. The bill depends on which hubs you turn on and, on many plans, how many contacts you store. Check current pricing, and read what the free tools leave out.",
        ],
        "fits": [
            "Choose HubSpot if you want one front office that can grow. Choose [Pipedrive](/tools/pipedrive/) if you only want a pipeline. Choose [Zoho CRM](/tools/zoho/) if you want a free edition with a hard cap of three users. Do not also subscribe to [Keap](/tools/keap/). One place for leads is enough. See [HubSpot and Pipedrive side by side](/vs/hubspot-vs-pipedrive/).",
        ],
        "related": ["pipedrive", "zoho", "activecampaign"],
    },
    {
        "slug": "pipedrive",
        "name": "Pipedrive",
        "site": "https://www.pipedrive.com/",
        "os": "Web",
        "free": False,
        "cats": ["crm"],
        "summary": "A sales CRM built around a visual pipeline. Each lead is a deal you move through stages. It does not run the job site.",
        "description": "Pipedrive is a pipeline CRM for following up on leads. What a small contractor uses it for, what it leaves out, and why the plan price needs a second look.",
        "does": [
            "Pipedrive is a sales CRM built around a board of deals. You drag a lead through stages. Activities and reminders sit on the deal. Email can connect so the thread is next to the card.",
            "It is for selling. It is not for daily logs, takeoffs, or crew schedules. Some add-ons extend it toward projects and campaigns. Those are optional, and they are easy to forget when you compare the headline price.",
        ],
        "who": [
            "An owner who loses bids in a notebook or in texts, and who will actually move the cards. Not the right tool if production is the problem and follow-up is already fine.",
        ],
        "pros": [
            "The pipeline is the product, so there is less to ignore.",
            "Reminders make a Thursday callback harder to lose.",
            "A small crew can understand it in a week.",
            "You can stop at the pipeline and not buy a marketing suite.",
        ],
        "cons": [
            "There are no daily logs, no takeoff, and no crew schedule.",
            "Marketing email is not the reason to buy it.",
            "It is a paid subscription from the start, and add-ons change the bill.",
            "If nobody updates the stages, it becomes a junk drawer with a monthly fee.",
        ],
        "pricing": [
            "Pipedrive is sold as a paid subscription. Check current pricing, including the seats you need and any add-on you are about to tick. Compare that total with a free CRM before you decide the pipeline is worth the fee.",
        ],
        "fits": [
            "This is the simple pipeline in the [starter kit](/starter-kit/). If you also want forms and email campaigns in the same login, read [HubSpot](/tools/hubspot/) first. If the leads already live in your job software, you may not need Pipedrive yet. The comparison page is [HubSpot vs Pipedrive](/vs/hubspot-vs-pipedrive/).",
        ],
        "related": ["hubspot", "zoho", "keap"],
    },
    {
        "slug": "zoho",
        "name": "Zoho CRM",
        "site": "https://www.zoho.com/crm/",
        "os": "Web, mobile",
        "free": True,
        "cats": ["crm"],
        "summary": "A sales CRM with leads, contacts, deals, and a free edition for up to three users. Other Zoho apps are separate products.",
        "description": "Zoho CRM tracks leads, contacts, and deals, with a free edition for up to three users. What a small shop gets, and which Zoho apps this page does not cover.",
        "does": [
            "Zoho CRM tracks leads, contacts, and deals, with tasks, email templates, and workflow rules. Web forms can create leads. There is a mobile app.",
            "Zoho sells many other products: books, projects, campaigns, and more. This page is only about Zoho CRM. Subscribing here does not give you the rest of the catalog.",
        ],
        "who": [
            "A small shop that wants a CRM without starting on a paid marketing suite, and that might add another Zoho app later on purpose. A reasonable fit for an owner and an office manager. It is not a field-service suite.",
        ],
        "pros": [
            "The free edition is enough to learn whether your shop will use a CRM.",
            "Leads, deals, and follow-up reminders are part of that free edition.",
            "Web forms can put an inquiry on a record instead of in a forgotten inbox.",
            "You can export your data if you leave.",
        ],
        "cons": [
            "The free edition caps users, contacts, email, and automation. Read the current caps.",
            "The wider Zoho catalog is a distraction. Add an app when you have a gap, not because it is on the menu.",
            "The screens are capable and dense.",
            "It will not draw a plan or dispatch a technician.",
        ],
        "pricing": [
            "Zoho publishes a free CRM edition for up to three users, with limits. Paid editions raise those limits and add process tools. Check current pricing and the free-edition caps before you build a process you will outgrow in a month.",
        ],
        "fits": [
            "Pick Zoho CRM to try a real pipeline at no software fee, with three people. Pick [Pipedrive](/tools/pipedrive/) if you want a calmer sales board and you will pay. Pick [HubSpot](/tools/hubspot/) if marketing and the CRM should be the same project. The longer note is [CRM software for contractors](/best/crm-for-contractors/).",
        ],
        "related": ["pipedrive", "hubspot", "keap"],
    },
    {
        "slug": "keap",
        "name": "Keap",
        "site": "https://keap.com/",
        "os": "Web",
        "free": False,
        "cats": ["crm", "email"],
        "summary": "Small-business CRM and automation: contacts, a pipeline, email, quotes, and invoices. Formerly Infusionsoft. The setup is the work.",
        "description": "Keap combines a small-business CRM with email automation, quotes, and invoices. Who should take on the setup, and who already owns a tool that overlaps it.",
        "does": [
            "Keap is a small-business CRM with marketing automation. Contacts and tags, a pipeline, email broadcasts, automated sequences, forms, quotes a customer can accept, and invoices. The point is that a lead can move from a form to an email to a quote without you retyping the name.",
            "It was formerly called Infusionsoft. Quotes here are sales quotes. They are not a construction takeoff. Complex bids still belong in an estimating tool.",
        ],
        "who": [
            "An owner who wants follow-up to happen while they are on a job, and who will sit down and build the campaigns. A poor fit if you send a handful of emails from your phone and that already works, or if you want the whole thing understood by Friday.",
        ],
        "pros": [
            "CRM, email, quotes, and invoices can live in one login.",
            "Automation can nudge a lead who has not accepted a quote.",
            "Tags are a practical way to separate an open bid from a past customer.",
            "It is built for small businesses, not an enterprise sales floor.",
        ],
        "cons": [
            "The value shows up after setup. The setup is the work.",
            "It overlaps [HubSpot](/tools/hubspot/), [Pipedrive](/tools/pipedrive/), and [ActiveCampaign](/tools/activecampaign/). Pick one home for leads.",
            "A Keap quote is not a drawing or a material takeoff.",
            "Ask whether paid onboarding is part of the offer in front of you. Do not discover that after you have started.",
        ],
        "pricing": [
            "Keap publishes package pricing rather than a long menu of tiny plans. Check the current price and what is included. Do not compare the monthly number with a bare email tool until you know you will use the CRM and the quotes.",
        ],
        "fits": [
            "Choose Keap when you want the CRM and the email in one small-business package and you will do the setup. If you already have a CRM, [ActiveCampaign](/tools/activecampaign/) is the narrower add-on. Read [ActiveCampaign vs Keap](/vs/activecampaign-vs-keap/) before you buy either.",
        ],
        "related": ["activecampaign", "hubspot", "pipedrive"],
    },
    {
        "slug": "activecampaign",
        "name": "ActiveCampaign",
        "site": "https://www.activecampaign.com/",
        "os": "Web",
        "free": False,
        "cats": ["email"],
        "summary": "Email marketing and automation, with tags, campaigns, and a CRM pipeline if you want sales and email in one login.",
        "description": "ActiveCampaign sends email campaigns and automations, and it includes a CRM. When a contractor should add it, and when the current toolbox is enough.",
        "does": [
            "ActiveCampaign is email marketing and automation, with a CRM attached. You send newsletters and build sequences: a form is filled in, a tag is applied, a short run of emails goes out. Deals and a pipeline are there if you want sales and email together.",
            "Deliverability still depends on a list of people who asked to hear from you, and on mail that is actually yours. The software does not repair a messy list.",
        ],
        "who": [
            "A contractor who already has a place to run jobs, and who wants open bids and past customers to hear from them on purpose. Estimate follow-up, seasonal reminders, a request for a review. Too much tool if a few emails from your phone are working.",
        ],
        "pros": [
            "Tags and automations are the core, and they are flexible.",
            "Email and a simple pipeline can stay together.",
            "It is a sensible add-on beside job software that is weak at follow-up.",
            "You can start with one sequence. You do not have to rebuild the brand first.",
        ],
        "cons": [
            "It is another login if your CRM already sends the email you need.",
            "It is not construction software.",
            "The bill moves when your list or your plan changes.",
            "Someone has to write the emails. An empty automation does not follow up.",
        ],
        "pricing": [
            "ActiveCampaign is a paid subscription. Price depends on your contact count and the plan. Check current pricing before you import an old spreadsheet of every phone number you have ever saved.",
        ],
        "fits": [
            "Add it when follow-up email is the gap and the CRM you chose does not cover it. Skip it if you chose [HubSpot](/tools/hubspot/) or [Keap](/tools/keap/) and you are actually using their email. The direct comparison is [ActiveCampaign vs Keap](/vs/activecampaign-vs-keap/).",
        ],
        "related": ["keap", "hubspot"],
    },
    {
        "slug": "monday",
        "name": "monday.com",
        "site": "https://monday.com/",
        "os": "Web, iOS, Android",
        "free": True,
        "cats": ["project-management"],
        "summary": "A work platform of boards, owners, and dates. Useful for multi-step jobs. It is not a construction job file, and monday also sells other products.",
        "description": "monday.com tracks tasks and dates on boards. When a remodel needs that, when a free plan is enough to try it, and why it does not replace construction software.",
        "does": [
            "monday.com organizes work on boards. Rows are items, such as tasks, phases, or selections. Columns hold the owner, the status, and the dates. You can switch views, automate repetitive updates, and build a dashboard.",
            "monday.com also sells a CRM and a service product. This page is about the work platform. A blank board does not know what a drywall job needs. You bring the process, or you start from a template and then change it.",
        ],
        "who": [
            "A remodeler or small general contractor whose jobs have many steps and more than one person touching them: selections, inspections, submittals, punch. Less useful if the crew already lives in construction software and does not want a second schedule.",
        ],
        "pros": [
            "You can shape the board to the job instead of accepting a fixed construction menu.",
            "Owners, dates, and status are visible without calling another meeting.",
            "A free plan exists, with tight limits, so you can see whether a board helps.",
            "There are phone apps.",
        ],
        "cons": [
            "You have to build the process. The board will not invent a solid one.",
            "It will not produce a takeoff, a lien waiver, or a job-cost report.",
            "Timeline and Gantt views are not on every plan. Check before you rely on them.",
            "It is easy to duplicate a schedule you already keep in [Contractor Foreman](/tools/contractor-foreman/).",
        ],
        "pricing": [
            "monday.com publishes a free plan with limits on seats and boards, and paid plans above it. Check current pricing. Confirm that the view you want, especially a timeline, is on the plan you are about to choose.",
        ],
        "fits": [
            "Buy it when a job has many moving parts and your job software is not showing them. Do not buy it as a substitute for [Contractor Foreman](/tools/contractor-foreman/) if you do not have a job file yet. [Handoff](/tools/handoff/) also carries a schedule on higher plans. One schedule is enough.",
        ],
        "related": ["contractor-foreman", "handoff"],
    },
    {
        "slug": "rosie",
        "name": "Rosie",
        "site": "https://heyrosie.com/",
        "os": "Web",
        "free": False,
        "cats": ["ai-helpers"],
        "summary": "An AI answering service that picks up, answers from what it knows about your business, and sends you a summary. It does not run the job.",
        "description": "Rosie is an AI answering service for small businesses, including home-service crews. What it handles on a call, what it does not schedule, and how the plans are priced.",
        "does": [
            "Rosie is an AI answering service. It picks up when you cannot, answers from what it learned about your business, and sends you a summary by text or email. Depending on the plan, it can send an appointment link or book on a calendar. Calls can be transcribed and recorded.",
            "Home-service companies are one of the audiences they sell to. Rosie is a receptionist. It is not a CRM, and it is not the board that schedules your crew.",
        ],
        "who": [
            "An owner who misses calls while on the tools, and who already knows voicemail is losing work. You should decide which calls transfer to a person. It is a weak fit if you answer the phone yourself and that is not the leak.",
        ],
        "pros": [
            "It answers after hours without a call-center seat.",
            "You get a summary instead of a full voicemail box.",
            "It can be trained from your website and your business profile.",
            "A small shop can try it without hiring a front desk.",
        ],
        "cons": [
            "It only helps if someone still calls back, books the work, and shows up.",
            "Callers are not talking to you. Listen to recordings and fix bad answers.",
            "Plans include minute limits. A busy board can outgrow the entry plan.",
            "It does not know the crew schedule unless you connect a calendar, and even then it is not your dispatch board.",
        ],
        "pricing": [
            "Rosie advertises plans starting at $49 a month, with higher plans for more minutes and for booking. Check current pricing and the minute cap before you send the office number to it.",
        ],
        "fits": [
            "Add Rosie when missed calls are already costing jobs. Keep leads in [Pipedrive](/tools/pipedrive/), [HubSpot](/tools/hubspot/), or your job software, and keep the work in [Contractor Foreman](/tools/contractor-foreman/) or a field-service app. Rosie does not replace those.",
        ],
        "related": ["contractor-foreman", "pipedrive"],
    },
]

CATEGORIES = [
    {
        "slug": "field-service",
        "short": "Field service",
        "name": "Field service and job management",
        "h1": "Field service and job software",
        "description": "Software for scheduling work, running the job, and getting paid. Notes on Contractor Foreman, and on Jobber and Housecall Pro, which are not affiliate links.",
        "lede": "Software for scheduling the work, keeping the job file, and getting paid. Project crews and service-call crews do not want the same product.",
        "tools": ["contractor-foreman"],
        "body": [
            "Contractor Foreman is the job system on this list. It is built for construction projects: estimates, schedules, daily logs, change orders, and invoices. If that is the shape of your week, start there.",
            "[Jobber](https://www.getjobber.com/) and [Housecall Pro](https://www.housecallpro.com/) are the names contractors already know for home-service work: scheduling visits, sending quotes, invoicing, and messaging the customer. They are not affiliate links. If your week is service calls, read them before you buy a project suite.",
            "An answering service is not job software. If the leak is the phone, see [Rosie](/tools/rosie/). If the leak is a drawing, see the [estimating notes](/categories/estimating/). The longer sorting guide is [job software for contractors](/best/job-software-for-contractors/).",
        ],
    },
    {
        "slug": "estimating",
        "short": "Estimating",
        "name": "Estimating and takeoff",
        "h1": "Estimating and takeoff",
        "description": "Ways a small contractor turns a walkthrough into a price. Notes on ArcSite, Handoff, and the estimates inside Contractor Foreman.",
        "lede": "Three different ways to get to a number. Pick the one that matches how you already bid. Buying all three is how software piles up.",
        "tools": ["arcsite", "handoff", "contractor-foreman"],
        "body": [
            "[ArcSite](/tools/arcsite/) is for crews who sell from a drawing. You sketch on site, the material list comes off the drawing, and the proposal follows.",
            "[Handoff](/tools/handoff/) is for crews who sell from a scope. It drafts a residential estimate from notes, photos, or a voice note. You review every line before it goes out.",
            "[Contractor Foreman](/tools/contractor-foreman/) estimates inside the job file. Choose it when the estimate needs to become the schedule and the invoice, and you do not need a separate drawing tool.",
            "Use one estimating path at the start. The [starter kit](/starter-kit/) makes that choice explicit.",
        ],
    },
    {
        "slug": "crm",
        "short": "CRM",
        "name": "CRM and sales",
        "h1": "CRM and sales tools",
        "description": "Where a small contractor keeps leads so they do not die in a text thread. Notes on HubSpot, Pipedrive, Zoho CRM, and Keap.",
        "lede": "A CRM is where leads go so they do not die in a text thread. It is not where the job gets built.",
        "tools": ["hubspot", "pipedrive", "zoho", "keap"],
        "body": [
            "[Pipedrive](/tools/pipedrive/) if you want a pipeline and you will pay for it. [Zoho CRM](/tools/zoho/) if you want to try a free edition with up to three users. [HubSpot](/tools/hubspot/) if forms, email, and the database should grow in one place. [Keap](/tools/keap/) if you want CRM, email, and quotes together and you will do the setup.",
            "Buy one. [HubSpot vs Pipedrive](/vs/hubspot-vs-pipedrive/) is the short version of the first decision. The longer sorting guide is [CRM software for contractors](/best/crm-for-contractors/).",
            "Jobber, Housecall Pro, and Contractor Foreman also store customers. If every lead is already a job, you may not need a separate CRM this month.",
        ],
    },
    {
        "slug": "email",
        "short": "Email",
        "name": "Email marketing",
        "h1": "Email marketing",
        "description": "Email you send on purpose: follow-up and the occasional newsletter. Notes on ActiveCampaign and Keap, and when you can skip both.",
        "lede": "Email you send on purpose. Follow-up on an open bid, a note to past customers, a reminder before the season hits. Not a blast to everyone you have ever met.",
        "tools": ["activecampaign", "keap"],
        "body": [
            "[ActiveCampaign](/tools/activecampaign/) is the email tool, with a CRM if you want it. [Keap](/tools/keap/) is a CRM that includes email, quotes, and invoices. If you already run [HubSpot](/tools/hubspot/), use HubSpot's email before you add another login.",
            "Zoho also sells an email product. It is separate from Zoho CRM, and this site does not have a page for it.",
            "Read [ActiveCampaign vs Keap](/vs/activecampaign-vs-keap/) if you are down to those two. Skip both if you are not willing to write the emails.",
        ],
    },
    {
        "slug": "project-management",
        "short": "Project management",
        "name": "Project management",
        "h1": "Project management",
        "description": "Boards for jobs with a lot of steps. What monday.com is good at, and when the schedule should stay in your construction software.",
        "lede": "A board of tasks, owners, and dates. Useful when a job has many steps. A poor substitute for a construction job file.",
        "tools": ["monday"],
        "body": [
            "[monday.com](/tools/monday/) is the board on this list. You shape it to selections, inspections, and punch items. A free plan exists so you can find out whether you will use it.",
            "If the schedule is the crew, the subs, and the daily log, that schedule belongs in [Contractor Foreman](/tools/contractor-foreman/). [Handoff](/tools/handoff/) can carry a schedule on higher plans once the estimate exists. Keep one schedule, not three.",
        ],
    },
    {
        "slug": "ai-helpers",
        "short": "AI helpers",
        "name": "AI helpers",
        "h1": "AI helpers",
        "description": "Two narrow AI tools: Handoff drafts an estimate you still have to read, and Rosie answers the phone when you are on the tools.",
        "lede": "Two narrow tools. One drafts an estimate. One answers the phone. Neither should send a price you have not read, or promise a start date you cannot keep.",
        "tools": ["handoff", "rosie"],
        "body": [
            "[Handoff](/tools/handoff/) drafts a residential estimate from your notes, photos, or a scope, using your prices. You review it. [Rosie](/tools/rosie/) picks up the phone, answers from what it knows about the business, and sends you a summary.",
            "That is the list. A general chatbot is not a construction department. If you want the wider stack, start with the [starter kit](/starter-kit/) rather than collecting AI logins.",
        ],
    },
]

TOOL_BY_SLUG = {tool["slug"]: tool for tool in TOOLS}
CATEGORY_BY_SLUG = {category["slug"]: category for category in CATEGORIES}


def tool_card(tool: dict, linked: bool = True) -> str:
    cats = ", ".join(CATEGORY_BY_SLUG[slug]["short"] for slug in tool["cats"])
    title = (
        f'<a href="/tools/{tool["slug"]}/">{html.escape(tool["name"])}</a>'
        if linked
        else html.escape(tool["name"])
    )
    return f"""<article class="card">
  <p class="kicker">{html.escape(cats)}</p>
  <h3>{title}</h3>
  <p>{html.escape(tool["summary"])}</p>
  <p class="card-actions">{visit(tool["slug"], tool["name"])} <a href="/tools/{tool["slug"]}/">Read the notes</a></p>
</article>"""


def related_list(slugs: list[str]) -> str:
    items = []
    for slug in slugs:
        tool = TOOL_BY_SLUG[slug]
        items.append(f'<a href="/tools/{slug}/">{html.escape(tool["name"])}</a>')
    return "<p>" + " · ".join(items) + "</p>"


def page_web(path: str, title: str, description: str, crumbs_items: list[tuple[str, str]]) -> list[dict]:
    graph = [
        {
            "@type": "WebPage",
            "@id": SITE + path,
            "url": SITE + path,
            "name": title,
            "description": description,
            "inLanguage": "en",
            "dateModified": DATE_ISO,
            "isPartOf": {"@type": "WebSite", "name": "Krokobyte", "url": SITE + "/"},
        },
        breadcrumb_ld(crumbs_items),
    ]
    return graph


def tool_page(tool: dict) -> dict:
    primary = CATEGORY_BY_SLUG[tool["cats"][0]]
    path = f'/tools/{tool["slug"]}/'
    title = f'{tool["name"]} — Krokobyte'
    trail = [("/", "Home"), (f'/categories/{primary["slug"]}/', primary["short"]), (path, tool["name"])]
    cat_links = " · ".join(
        f'<a href="/categories/{slug}/">{html.escape(CATEGORY_BY_SLUG[slug]["short"])}</a>'
        for slug in tool["cats"]
    )
    software = {
        "@type": "SoftwareApplication",
        "name": tool["name"],
        "applicationCategory": "BusinessApplication",
        "operatingSystem": tool["os"],
        "url": tool["site"],
        "description": tool["summary"],
    }
    if tool["free"]:
        software["isAccessibleForFree"] = True
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">{cat_links}</p>
  <h1>{html.escape(tool["name"])}</h1>
  <p class="lede">{html.escape(tool["summary"])}</p>
  <p class="meta-line">Notes written in {DATE_LABEL} from public product information. Not a report from a live job.</p>
  {DISCLOSURE}
  <p class="actions">{visit(tool["slug"], tool["name"])}</p>
  <p class="fine">The Visit button opens the vendor site in a new tab.</p>
</header>
<section class="prose">
  <h2>What it does</h2>
  {paras(tool["does"])}
</section>
<section class="prose">
  <h2>Who it is for</h2>
  {paras(tool["who"])}
</section>
<section>
  <h2>Pros and cons</h2>
  <div class="split">
    <article class="card">
      <h3>Pros</h3>
      {bullets(tool["pros"])}
    </article>
    <article class="card">
      <h3>Cons</h3>
      {bullets(tool["cons"])}
    </article>
  </div>
</section>
<section class="prose">
  <h2>Pricing</h2>
  {paras(tool["pricing"])}
</section>
<section class="prose">
  <h2>Where it fits</h2>
  {paras(tool["fits"])}
  <h3>Related notes</h3>
  {related_list(tool["related"])}
</section>"""
    graph = page_web(path, title, tool["description"], trail)
    graph.append(software)
    return {
        "path": path,
        "title": title,
        "description": tool["description"],
        "body": body,
        "graph": graph,
        "footer": "tool",
        "nav_label": tool["name"],
    }


def category_page(category: dict) -> dict:
    path = f'/categories/{category["slug"]}/'
    title = f'{category["h1"]} — Krokobyte'
    trail = [("/", "Home"), (path, category["short"])]
    cards = "\n".join(tool_card(TOOL_BY_SLUG[slug]) for slug in category["tools"])
    item_list = {
        "@type": "ItemList",
        "name": category["h1"],
        "itemListOrder": "https://schema.org/ItemListOrderAscending",
        "numberOfItems": len(category["tools"]),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index,
                "name": TOOL_BY_SLUG[slug]["name"],
                "url": f'{SITE}/tools/{slug}/',
            }
            for index, slug in enumerate(category["tools"], start=1)
        ],
    }
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Category</p>
  <h1>{html.escape(category["h1"])}</h1>
  <p class="lede">{html.escape(category["lede"])}</p>
  {DISCLOSURE}
</header>
<section>
  <h2>On this page</h2>
  <div class="card-grid tools">
    {cards}
  </div>
</section>
<section class="prose">
  <h2>How to choose</h2>
  {paras(category["body"])}
</section>"""
    graph = page_web(path, title, category["description"], trail)
    graph.append(item_list)
    return {
        "path": path,
        "title": title,
        "description": category["description"],
        "body": body,
        "graph": graph,
        "footer": "category",
        "nav_label": category["short"],
    }


def home_page() -> dict:
    path = "/"
    title = "Krokobyte — Practical software for small contractors"
    description = "A free directory of job tools, estimating apps, CRMs, and AI helpers for small contractors and local shops. Plain notes, with affiliate links disclosed."
    category_cards = []
    for category in CATEGORIES:
        names = ", ".join(TOOL_BY_SLUG[slug]["name"] for slug in category["tools"])
        category_cards.append(
            f"""<article class="card">
  <p class="kicker">{len(category["tools"])} {"tool" if len(category["tools"]) == 1 else "tools"}</p>
  <h3><a href="/categories/{category["slug"]}/">{html.escape(category["short"])}</a></h3>
  <p>{html.escape(category["lede"])}</p>
  <p class="fine">{html.escape(names)}</p>
</article>"""
        )
    featured_slugs = ["contractor-foreman", "handoff", "pipedrive", "rosie"]
    featured = "\n".join(tool_card(TOOL_BY_SLUG[slug]) for slug in featured_slugs)
    graph = [
        {
            "@type": "WebSite",
            "@id": SITE + "/#website",
            "name": "Krokobyte",
            "url": SITE + "/",
            "description": description,
            "inLanguage": "en",
            "publisher": {"@id": SITE + "/#organization"},
        },
        {
            "@type": "Organization",
            "@id": SITE + "/#organization",
            "name": "Krokobyte",
            "url": SITE + "/",
            "logo": SITE + "/favicon.svg",
            "description": "A free directory of practical software for small contractors and local businesses.",
            "founder": {
                "@type": "Person",
                "name": "Jason Marcial",
                "url": "https://mbsandcompany.com/",
            },
        },
        {
            "@type": "WebPage",
            "@id": SITE + "/",
            "url": SITE + "/",
            "name": title,
            "description": description,
            "isPartOf": {"@id": SITE + "/#website"},
            "about": {"@id": SITE + "/#organization"},
            "dateModified": DATE_ISO,
            "inLanguage": "en",
        },
        {
            "@type": "ItemList",
            "name": "Software categories",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": index,
                    "name": category["name"],
                    "url": f'{SITE}/categories/{category["slug"]}/',
                }
                for index, category in enumerate(CATEGORIES, start=1)
            ],
        },
    ]
    body = f"""<section class="hero">
  <div>
    <p class="kicker">For small contractors and local shops</p>
    <h1>Practical software for people who do the work.</h1>
    <p class="lede">Krokobyte is a free directory of job tools, estimating apps, CRMs, and a couple of AI helpers. The notes are short on purpose. A small crew does not need a feature matrix.</p>
    <p class="byline">Written by <a href="/about/">Jason Marcial</a>, who runs contracting businesses and <a href="https://mbsandcompany.com/">MBS &amp; Company</a>. There are no display ads on this site.</p>
    <p class="actions"><a class="button" href="/starter-kit/">See a starter stack</a> <a class="button secondary" href="#categories">Browse categories</a></p>
  </div>
  <aside class="stack-card">
    <h2>If you are starting from zero</h2>
    <p class="fine">Four decisions, not ten subscriptions.</p>
    <ol class="stack">
      <li><a href="/tools/contractor-foreman/"><strong>Contractor Foreman</strong><span>Run the job</span></a></li>
      <li><a href="/categories/estimating/"><strong>Handoff or ArcSite</strong><span>Price the work</span></a></li>
      <li><a href="/categories/crm/"><strong>One CRM</strong><span>Keep the leads</span></a></li>
      <li><a href="/tools/rosie/"><strong>Rosie, if the phone is the leak</strong><span>Answer when you cannot</span></a></li>
    </ol>
  </aside>
</section>
<section id="categories">
  <div class="section-head">
    <h2>Browse by the job the software does</h2>
    <p>Categories overlap. A tool can sit in more than one place. The notes say so.</p>
  </div>
  <div class="card-grid">
    {"".join(category_cards)}
  </div>
</section>
<section>
  <div class="section-head">
    <h2>Featured tools</h2>
    <p>A cross-section, not a ranking. Read the notes before you click through to a vendor.</p>
  </div>
  {DISCLOSURE}
  <div class="card-grid tools">
    {featured}
  </div>
</section>
<section>
  <div class="section-head">
    <h2>Comparisons</h2>
    <p>Short pages for the choices that usually come up. No scores.</p>
  </div>
  <div class="card-grid">
    <article class="card">
      <h3><a href="/best/crm-for-contractors/">CRM for contractors</a></h3>
      <p>Pipedrive, HubSpot, Zoho CRM, or Keap, depending on the gap.</p>
    </article>
    <article class="card">
      <h3><a href="/best/job-software-for-contractors/">Job software for contractors</a></h3>
      <p>Projects and service calls are different weeks. The software should match the week.</p>
    </article>
    <article class="card">
      <h3><a href="/vs/hubspot-vs-pipedrive/">HubSpot vs Pipedrive</a></h3>
      <p>A wide front office, or a pipeline and little else.</p>
    </article>
    <article class="card">
      <h3><a href="/vs/activecampaign-vs-keap/">ActiveCampaign vs Keap</a></h3>
      <p>Email you add beside a CRM, or a CRM that includes the email.</p>
    </article>
  </div>
</section>
<section>
  <div class="section-head">
    <h2>How these notes are written</h2>
  </div>
  <div class="card-grid">
    <article class="card">
      <h3>Fit for a small crew</h3>
      <p>The question is whether a shop with a few people will still be using it in a month.</p>
    </article>
    <article class="card">
      <h3>Money is disclosed</h3>
      <p>Visit links may pay a commission. Jobber and Housecall Pro are named when they fit, and they are not affiliate links.</p>
    </article>
    <article class="card">
      <h3>No invented scores</h3>
      <p>There are no star ratings and no made-up user counts. If a price is mentioned, it is dated and you should check it.</p>
    </article>
  </div>
</section>
<section class="band">
  <div>
    <h2>A stack for a small crew</h2>
    <p>What to set up first, what to skip, and where to get help if you do not want to do the setup alone.</p>
  </div>
  <a class="button" href="/starter-kit/">Open the starter kit</a>
</section>"""
    return {
        "path": path,
        "title": title,
        "description": description,
        "body": body,
        "graph": graph,
        "footer": None,
        "nav_label": "Home",
    }


def comparison_table(caption: str, left: str, right: str, rows: list[tuple[str, str, str]]) -> str:
    body_rows = []
    for question, a, b in rows:
        body_rows.append(
            "<tr>"
            f"<th scope=\"row\">{rich(question)}</th>"
            f"<td data-label=\"{attr(left)}\">{rich(a)}</td>"
            f"<td data-label=\"{attr(right)}\">{rich(b)}</td>"
            "</tr>"
        )
    return f"""<div class="table-wrap">
  <table class="compare">
    <caption>{html.escape(caption)}</caption>
    <thead>
      <tr>
        <th scope="col">Question</th>
        <th scope="col">{html.escape(left)}</th>
        <th scope="col">{html.escape(right)}</th>
      </tr>
    </thead>
    <tbody>
      {"".join(body_rows)}
    </tbody>
  </table>
</div>"""


def guide_crm() -> dict:
    path = "/best/crm-for-contractors/"
    title = "CRM software for small contractors — Krokobyte"
    description = "How to choose a CRM for a small contracting business: Pipedrive, HubSpot, Zoho CRM, or Keap, and when the customers should stay in the job software."
    trail = [("/", "Home"), ("/categories/crm/", "CRM"), (path, "CRM for contractors")]
    rows_note = paras(
        [
            "People search for a single winner. A small contractor does not have one. The right CRM is the one that matches the leak, and that you will still open on a Thursday.",
            "None of these run the job. Estimates, crew schedules, and daily logs belong in [job software](/best/job-software-for-contractors/). A CRM tracks the conversation before the work, and sometimes after it.",
        ]
    )
    sections = [
        (
            "Start here if leads die in texts",
            "You bid the work, then the follow-up depends on memory. [Pipedrive](/tools/pipedrive/) is a pipeline and reminders. You will pay from the first month. It is the right shape if you will move the cards and you do not want a marketing project.",
        ),
        (
            "Start here if you want a free edition",
            "[Zoho CRM](/tools/zoho/) publishes a free edition for up to three users, with limits on contacts and automation. Use it to find out whether anyone in the shop will log a lead. [HubSpot](/tools/hubspot/) also has free CRM tools, with a wider product waiting behind them.",
        ),
        (
            "Start here if the website should feed the list",
            "[HubSpot](/tools/hubspot/) is the better fit when a form on the site, the contacts, and later the email should be one system. The risk is paying for hubs you do not use. Read the invoice. The side-by-side is [HubSpot vs Pipedrive](/vs/hubspot-vs-pipedrive/).",
        ),
        (
            "Start here if quotes and email go together",
            "[Keap](/tools/keap/) puts the CRM, the email, the quote, and the invoice in one small-business package. Choose it when you will do the setup. Do not add it on top of HubSpot or Pipedrive.",
        ),
        (
            "Start here if the customer already has a job file",
            "[Contractor Foreman](/tools/contractor-foreman/) stores customers on the job. [Jobber](https://www.getjobber.com/) and [Housecall Pro](https://www.housecallpro.com/) do the same for service businesses, and they are not affiliate links. If every inquiry becomes a scheduled visit, fix that workflow before you rent a second database.",
        ),
    ]
    blocks = []
    for heading, text in sections:
        blocks.append(f"<h3>{html.escape(heading)}</h3>\n<p>{rich(text)}</p>")
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Guide</p>
  <h1>CRM software for small contractors</h1>
  <p class="lede">Four CRMs, one decision. Pick the leak you actually have. Leave the other three alone.</p>
  {DISCLOSURE}
</header>
<section class="prose">
  {rows_note}
  {"".join(blocks)}
  <p class="actions">{visit("pipedrive", "Pipedrive")} {visit("hubspot", "HubSpot")}</p>
  <p>More pages: [Zoho CRM](/tools/zoho/), [Keap](/tools/keap/), and the [CRM category](/categories/crm/).</p>
</section>"""
    graph = page_web(path, title, description, trail)
    graph.append(
        {
            "@type": "ItemList",
            "name": "CRMs covered for small contractors",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": index,
                    "name": name,
                    "url": f"{SITE}/tools/{slug}/",
                }
                for index, (slug, name) in enumerate(
                    [("pipedrive", "Pipedrive"), ("zoho", "Zoho CRM"), ("hubspot", "HubSpot"), ("keap", "Keap")],
                    start=1,
                )
            ],
        }
    )
    return page_dict(path, title, description, body, graph, "CRM for contractors")


def guide_jobs() -> dict:
    path = "/best/job-software-for-contractors/"
    title = "Job software for small contractors — Krokobyte"
    description = "How a small contractor picks job software: Contractor Foreman for projects, Jobber or Housecall Pro for service calls, and what not to mix in on day one."
    trail = [("/", "Home"), ("/categories/field-service/", "Field service"), (path, "Job software")]
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Guide</p>
  <h1>Job software for small contractors</h1>
  <p class="lede">Match the software to the week you actually work. A remodel and a day of service calls are not the same operation.</p>
  {DISCLOSURE}
</header>
<section class="prose">
  <h2>If the work is a project</h2>
  {paras([
    "[Contractor Foreman](/tools/contractor-foreman/) is the construction file on this list: estimate, schedule, daily log, change order, invoice. It fits remodeling and trade work that lasts more than a visit. It is more software than a one-hour service call needs.",
  ])}
  <h2>If the work is service visits</h2>
  {paras([
    "Look at [Jobber](https://www.getjobber.com/) and [Housecall Pro](https://www.housecallpro.com/) before you buy a project suite. Both are known for scheduling, quotes, invoices, and customer messages in home service. This site does not earn a commission on either of them. They are here because leaving them out would be bad advice.",
  ])}
  <h2>What is not the job file</h2>
  {paras([
    "[Rosie](/tools/rosie/) answers the phone. [monday.com](/tools/monday/) is a board of tasks. [ArcSite](/tools/arcsite/) and [Handoff](/tools/handoff/) help you price the work. Any of those can sit beside the job file. None of them should be the only record of the job.",
    "Set up one operations tool first. The [starter kit](/starter-kit/) puts Contractor Foreman in that seat for a project crew, and it tells service businesses to look at the other two names before they buy.",
  ])}
  <p class="actions">{visit("contractor-foreman", "Contractor Foreman")}</p>
</section>"""
    graph = page_web(path, title, description, trail)
    graph.append(
        {
            "@type": "ItemList",
            "name": "Job software discussed for contractors",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Contractor Foreman",
                    "url": SITE + "/tools/contractor-foreman/",
                }
            ],
        }
    )
    return page_dict(path, title, description, body, graph, "Job software")


def vs_hubspot() -> dict:
    path = "/vs/hubspot-vs-pipedrive/"
    title = "HubSpot vs Pipedrive for contractors — Krokobyte"
    description = "HubSpot and Pipedrive compared for a small contractor: pipeline versus a wider front office, what neither one does on the job, and how to read the price."
    trail = [("/", "Home"), ("/categories/crm/", "CRM"), (path, "HubSpot vs Pipedrive")]
    table = comparison_table(
        "A practical comparison for a small contracting business. Check current pricing on both sites.",
        "HubSpot",
        "Pipedrive",
        [
            ("Main job", "Contacts, deals, email, and forms, with room to add marketing.", "A visual pipeline of deals, activities, and reminders."),
            ("You feel it when", "Leads come from the website and the follow-up is scattered.", "Bids die because nobody wrote down the next call."),
            ("Construction work", "Deals are not job costs, logs, or crew schedules.", "Deals are not job costs, logs, or crew schedules."),
            ("Starting out", "Free CRM tools exist. Paid hubs are separate.", "Paid from the start. Add-ons change the bill."),
            ("Overkill looks like", "Hubs you turned on and do not use.", "A board nobody updates, plus add-ons you forgot."),
            ("Skip it if", "You only need a pipeline and you want fewer screens.", "You want email campaigns and forms in the same login."),
        ],
    )
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Comparison</p>
  <h1>HubSpot vs Pipedrive</h1>
  <p class="lede">Both track sales. HubSpot can become the whole front office. Pipedrive stays closer to the pipeline. Neither one builds the job.</p>
  {DISCLOSURE}
  <p class="actions">{visit("hubspot", "HubSpot")} {visit("pipedrive", "Pipedrive")}</p>
</header>
<section>
  {table}
</section>
<section class="prose">
  <h2>How to choose</h2>
  {paras([
    "Choose [HubSpot](/tools/hubspot/) if a form on your site should create the contact, and you may want email in the same place later. Watch the paid hubs.",
    "Choose [Pipedrive](/tools/pipedrive/) if the only mess is the list of open bids and you will move the cards. Do not buy it as a marketing platform.",
    "Choose neither as the system of record for the work. That is [job software](/best/job-software-for-contractors/). If you want a free three-user CRM instead of either of these, read [Zoho CRM](/tools/zoho/).",
  ])}
</section>"""
    graph = page_web(path, title, description, trail)
    return page_dict(path, title, description, body, graph, "HubSpot vs Pipedrive")


def vs_email() -> dict:
    path = "/vs/activecampaign-vs-keap/"
    title = "ActiveCampaign vs Keap — Krokobyte"
    description = "ActiveCampaign and Keap compared for a small business: email automation beside a CRM, or a CRM that includes email, quotes, and invoices."
    trail = [("/", "Home"), ("/categories/email/", "Email"), (path, "ActiveCampaign vs Keap")]
    table = comparison_table(
        "Both can send follow-up email. The packages are not the same size. Check current pricing.",
        "ActiveCampaign",
        "Keap",
        [
            ("Main job", "Email campaigns and automations, with a CRM attached.", "A small-business CRM with email, quotes, and invoices."),
            ("You feel it when", "The job software is fine and the follow-up email is not.", "Leads, quotes, and email are scattered and you want one package."),
            ("Setup", "Start with one sequence. Someone still has to write it.", "The setup is the product. Ask what onboarding costs."),
            ("Construction bids", "It does not take off a plan or job-cost a remodel.", "A quote is not a takeoff. Complex bids belong elsewhere."),
            ("Overlap", "Skip it if HubSpot or Keap already sends the email you need.", "Skip it if you already pay for HubSpot or Pipedrive."),
            ("Price shape", "Paid plans that move with your contact count.", "Package pricing. Compare the whole package, not a bare email fee."),
        ],
    )
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Comparison</p>
  <h1>ActiveCampaign vs Keap</h1>
  <p class="lede">ActiveCampaign is the email tool you add. Keap is a bigger small-business system that includes the email. Most shops need one of those stories, not both products.</p>
  {DISCLOSURE}
  <p class="actions">{visit("activecampaign", "ActiveCampaign")} {visit("keap", "Keap")}</p>
</header>
<section>
  {table}
</section>
<section class="prose">
  <h2>How to choose</h2>
  {paras([
    "Choose [ActiveCampaign](/tools/activecampaign/) when the CRM decision is already made and the missing piece is a sequence: the open estimate, the past customer, the seasonal note.",
    "Choose [Keap](/tools/keap/) when you do not yet have a CRM and you want email, pipeline, quotes, and invoices to be the same project. Plan on setup time.",
    "Choose neither this month if you have not picked the [job software](/categories/field-service/) and you are not actually losing work to slow follow-up.",
  ])}
</section>"""
    graph = page_web(path, title, description, trail)
    return page_dict(path, title, description, body, graph, "ActiveCampaign vs Keap")


def starter_page() -> dict:
    path = "/starter-kit/"
    title = "A starter software stack for small contractors — Krokobyte"
    description = "A short software stack for a small contractor: one job file, one way to price work, one CRM, and a phone tool only if missed calls are the leak."
    trail = [("/", "Home"), (path, "Starter kit")]
    steps = [
        (
            "Run the job",
            "Contractor Foreman",
            "contractor-foreman",
            [
                "For a project crew, [Contractor Foreman](/tools/contractor-foreman/) is the file: estimate, schedule, daily log, change order, invoice. Set this up before you collect more logins.",
                "If your week is service visits rather than projects, stop and read [Jobber](https://www.getjobber.com/) and [Housecall Pro](https://www.housecallpro.com/). They are not affiliate links. A project suite can be the wrong kind of organized.",
            ],
        ),
        (
            "Price the work",
            "Handoff or ArcSite",
            None,
            [
                "Pick one. [Handoff](/tools/handoff/) drafts a residential estimate from notes, photos, or a scope. You review every line. [ArcSite](/tools/arcsite/) is for crews who draw the job and sell from that drawing.",
                "If Contractor Foreman’s estimate is already enough, buy neither yet.",
            ],
        ),
        (
            "Keep the leads",
            "One CRM",
            None,
            [
                "[Pipedrive](/tools/pipedrive/) if you want a pipeline and you will pay. [Zoho CRM](/tools/zoho/) if you want a free edition for up to three users. [HubSpot](/tools/hubspot/) if the website form and the email should grow in the same place.",
                "One CRM. The sorting page is [CRM software for contractors](/best/crm-for-contractors/). If every lead already becomes a job in the operations tool, you can wait.",
            ],
        ),
        (
            "Catch the phone",
            "Rosie",
            "rosie",
            [
                "Add [Rosie](/tools/rosie/) only if missed calls are already costing work. It answers, summarizes, and can book or send a link depending on the plan. It does not replace the job file or the CRM.",
            ],
        ),
    ]
    step_html = []
    for index, (title_text, product, slug, lines) in enumerate(steps, start=1):
        button = f'<p class="actions">{visit(slug, product)}</p>' if slug else ""
        step_html.append(
            f"""<li class="step">
  <span class="step-num">{index}</span>
  <div>
    <h3>{html.escape(title_text)}</h3>
    {paras(lines)}
    {button}
  </div>
</li>"""
        )
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Starter kit</p>
  <h1>A stack for a small crew</h1>
  <p class="lede">Four decisions. Most shops should stop at two or three. The goal is a stack you will still use when the week gets busy.</p>
  <p class="meta-line">A starting point from Jason Marcial. Not a list of tools he is paid to call winners, and not a requirement.</p>
  {DISCLOSURE}
</header>
<section>
  <ol class="steps">
    {"".join(step_html)}
  </ol>
</section>
<section class="prose">
  <h2>Add these only when you feel the gap</h2>
  {paras([
    "[ActiveCampaign](/tools/activecampaign/) when you want email sequences and your CRM is not already sending them.",
    "[Keap](/tools/keap/) when you would rather have CRM, email, and quotes as one package, and you do not already own HubSpot or Pipedrive. Read [ActiveCampaign vs Keap](/vs/activecampaign-vs-keap/).",
    "[monday.com](/tools/monday/) when a project has many internal steps and the job file is not showing them. Do not start here.",
  ])}
  <h2>Do not buy these at the same time</h2>
  {bullets([
    "HubSpot, Pipedrive, Zoho CRM, and Keap together. One CRM.",
    "Handoff and ArcSite on day one, unless you already know you both draw and want AI drafts.",
    "monday.com as a second schedule before the job file exists.",
  ])}
</section>
<section class="band">
  <div>
    <h2>Help setting it up</h2>
    <p>Software does not configure itself. <a href="https://mbsandcompany.com/">MBS &amp; Company</a> helps small construction companies with the business around the tools: the site, the follow-up, the books, the plan. Jason Marcial owns that practice and this directory. Hiring them is separate from any software commission, and you do not need to hire them to use this page.</p>
  </div>
  <a class="button" href="https://mbsandcompany.com/" rel="noopener" target="_blank">Talk to MBS &amp; Company<span class="visually-hidden"> (opens in a new tab)</span></a>
</section>"""
    graph = page_web(path, title, description, trail)
    graph.append(
        {
            "@type": "ItemList",
            "name": "Starter stack for a small contractor",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Contractor Foreman", "url": SITE + "/tools/contractor-foreman/"},
                {"@type": "ListItem", "position": 2, "name": "Handoff", "url": SITE + "/tools/handoff/"},
                {"@type": "ListItem", "position": 3, "name": "ArcSite", "url": SITE + "/tools/arcsite/"},
                {"@type": "ListItem", "position": 4, "name": "Pipedrive", "url": SITE + "/tools/pipedrive/"},
                {"@type": "ListItem", "position": 5, "name": "Rosie", "url": SITE + "/tools/rosie/"},
            ],
        }
    )
    return page_dict(path, title, description, body, graph, "Starter kit")


def disclosure_page() -> dict:
    path = "/disclosure/"
    title = "Affiliate disclosure — Krokobyte"
    description = "How Krokobyte earns money: affiliate commissions on software, a disclosed link to MBS & Company, and no display ads or paid placements."
    trail = [("/", "Home"), (path, "Disclosure")]
    names = ", ".join(f'<a href="/tools/{tool["slug"]}/">{html.escape(tool["name"])}</a>' for tool in TOOLS)
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Disclosure</p>
  <h1>Affiliate disclosure</h1>
  <p class="lede">Krokobyte is a directory. Some of the links can pay a commission. The notes are still supposed to be useful if you never click one.</p>
</header>
<section class="prose">
  <h2>Commissions</h2>
  {paras([
    "Visit buttons leave this site and open a vendor’s website. If that vendor pays an affiliate commission, Krokobyte may earn it when you become a customer. You do not pay extra because you started here.",
    "The button is marked for browsers and search engines as a sponsored link. A commission does not buy the wording on the page. Vendors do not pay to be included.",
  ])}
  <h2>What is on the list</h2>
  <p>The launch tools are {names}. They are here because they are practical fits for a small contractor or a local shop, and because they offer recurring affiliate programs this directory can use.</p>
  {paras([
    "[Jobber](https://www.getjobber.com/) and [Housecall Pro](https://www.housecallpro.com/) are named on the field-service pages because contractors ask about them. Those links are not affiliate links.",
  ])}
  <h2>MBS &amp; Company</h2>
  {paras([
    "I also own [MBS &amp; Company](https://mbsandcompany.com/), a consulting practice for small construction companies. The starter kit links there for people who want help setting a stack up. Hiring MBS is separate from any software commission. You can use every page on this site and never call.",
  ])}
  <h2>What these notes are not</h2>
  {paras([
    "They are not star ratings, lab tests, or reports from a job I ran with each product. They describe the product in general terms from public information, in language I would use with another contractor. Prices change. If a page mentions a price, it says when I saw it, and it tells you to check.",
  ])}
  <p>Questions: <a href="mailto:jasonm@mbsandcompany.com">jasonm@mbsandcompany.com</a>.</p>
  <p class="meta-line">Updated {DATE_LABEL}.</p>
</section>"""
    # The word "star ratings" contains "star" but the banned list no longer includes "star rating".
    # "star ratings" is fine. Wait, I said "They are not star ratings" - the banned list doesn't include that.
    graph = page_web(path, title, description, trail)
    return page_dict(path, title, description, body, graph, "Disclosure", footer="company")


def about_page() -> dict:
    path = "/about/"
    title = "About Krokobyte — Jason Marcial"
    description = "Krokobyte is Jason Marcial’s directory of practical software for small contractors. He also runs MBS & Company and his own construction businesses."
    trail = [("/", "Home"), (path, "About")]
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">About</p>
  <h1>About Krokobyte</h1>
  <p class="lede">A free directory of software for small contractors and local businesses, written in plain language.</p>
</header>
<section class="prose">
  {paras([
    "The name joins kroko, for crocodile, with byte. The work the site covers is not cute. Estimating, follow-up, invoices, and missed calls are ordinary problems, and the software around them is noisy.",
    "I am Jason Marcial. I run Krokobyte. I also run [MBS &amp; Company](https://mbsandcompany.com/), which helps small construction companies with marketing, branding, and the business side of the shop. I run construction businesses too, including drywall, paint, and bathrooms, based in South Jersey.",
    "I started this directory so the notes I would send another contractor live in one place. I share it with people who already talk to MBS &amp; Company. You can read it whether or not you ever hire us.",
    "The [starter kit](/starter-kit/) is the short version. The [disclosure](/disclosure/) explains the commissions. If you want the longer conversation about your own shop, that is the MBS site, or email [jasonm@mbsandcompany.com](mailto:jasonm@mbsandcompany.com).",
  ])}
</section>"""
    graph = page_web(path, title, description, trail)
    graph[0]["author"] = {"@type": "Person", "name": "Jason Marcial"}
    return page_dict(path, title, description, body, graph, "About", footer="company")


def privacy_page() -> dict:
    path = "/privacy/"
    title = "Privacy — Krokobyte"
    description = "What Krokobyte collects: no accounts and no analytics cookies. Hosting logs, affiliate clicks, and how to reach Jason Marcial."
    trail = [("/", "Home"), (path, "Privacy")]
    body = f"""{crumbs(trail)}
<header class="page-intro">
  <p class="kicker">Privacy</p>
  <h1>Privacy</h1>
  <p class="lede">This site does not ask you to make an account. This page says what still happens when you load it or follow a link.</p>
</header>
<section class="prose">
  <h2>Who publishes this</h2>
  {paras([
    "Krokobyte is published by Jason Marcial. Questions about this policy go to [jasonm@mbsandcompany.com](mailto:jasonm@mbsandcompany.com).",
  ])}
  <h2>What the site collects</h2>
  {paras([
    "There are no accounts, no comment forms, and no newsletter signup. Krokobyte does not set its own analytics or advertising cookies.",
    "The site is hosted on Cloudflare Pages. Cloudflare processes connection data, such as IP address and user agent, to deliver the pages and to protect the service. I do not use a separate analytics tool on top of that. Cloudflare’s own policy is at [cloudflare.com/privacypolicy](https://www.cloudflare.com/privacypolicy/).",
  ])}
  <h2>Affiliate links</h2>
  {paras([
    "A Visit button sends you to another company’s site. That company has its own privacy policy and may set its own cookies. The click passes through a short redirect on this domain. See the [disclosure](/disclosure/) for how commissions work.",
  ])}
  <h2>Email</h2>
  {paras([
    "If you email me, I use that message to reply. I do not add you to a mailing list because you asked a question.",
  ])}
  <h2>Children</h2>
  {paras([
    "This site is written for adults who run businesses. It is not directed at children.",
  ])}
  <h2>Changes</h2>
  <p>This page was updated in {DATE_LABEL}. If the site later adds a form or an analytics tool, this page should change in the same update.</p>
</section>"""
    graph = page_web(path, title, description, trail)
    return page_dict(path, title, description, body, graph, "Privacy", footer="company")


def not_found_page() -> dict:
    body = """<header class="page-intro">
  <p class="kicker">404</p>
  <h1>That page is not here.</h1>
  <p class="lede">The link may be old, or the page never existed. The directory is small enough to browse from the home page.</p>
  <p class="actions"><a class="button" href="/">Back to the home page</a> <a class="button secondary" href="/starter-kit/">Starter kit</a></p>
</header>
<section class="prose">
  <p>You can also start with <a href="/categories/field-service/">job tools</a>, <a href="/categories/estimating/">estimating</a>, or <a href="/categories/crm/">CRM</a>.</p>
</section>"""
    return {
        "path": "/404.html",
        "title": "Page not found — Krokobyte",
        "description": "",
        "body": body,
        "graph": [],
        "footer": None,
        "nav_label": "",
        "noindex": True,
    }


def page_dict(path, title, description, body, graph, nav_label, footer="guide"):
    return {
        "path": path,
        "title": title,
        "description": description,
        "body": body,
        "graph": graph,
        "footer": footer,
        "nav_label": nav_label,
    }


def header(current: str) -> str:
    links = []
    for href, label in NAV:
        current_attr = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{current_attr}>{html.escape(label)}</a>')
    return f"""<header class="site-header">
  <a class="skip" href="#content">Skip to content</a>
  <div class="wrap header-inner">
    <a class="logo" href="/" aria-label="Krokobyte, home">{LOGO}<span class="wordmark">kroko<em>byte</em></span></a>
    <input id="nav-toggle" class="nav-toggle" type="checkbox" aria-controls="site-nav">
    <label id="menu-label" class="menu-toggle" for="nav-toggle"><span class="when-closed">Menu</span><span class="when-open">Close</span></label>
    <nav id="site-nav" class="site-nav" aria-label="Primary">
      {"".join(links)}
    </nav>
  </div>
</header>"""


def footer(pages: list[dict]) -> str:
    columns = {
        "category": [],
        "tool": [],
        "guide": [],
        "company": [],
    }
    for page in pages:
        key = page.get("footer")
        if key in columns:
            columns[key].append(page)

    def items(group: list[dict]) -> str:
        lis = "\n".join(
            f'<li><a href="{page["path"]}">{html.escape(page["nav_label"])}</a></li>' for page in group
        )
        return f"<ul>\n{lis}\n</ul>"

    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <p class="footer-title">Krokobyte</p>
        <p>A free directory for small contractors and local shops. Some Visit links can earn a commission. That does not change the price you pay.</p>
        <ul>
          <li><a href="/">Home</a></li>
          {"".join(f'<li><a href="{page["path"]}">{html.escape(page["nav_label"])}</a></li>' for page in columns["company"])}
          <li><a href="https://mbsandcompany.com/" rel="noopener" target="_blank">MBS &amp; Company<span class="visually-hidden"> (opens in a new tab)</span></a></li>
        </ul>
      </div>
      <div>
        <p class="footer-title">Categories</p>
        {items(columns["category"])}
      </div>
      <div>
        <p class="footer-title">Tools</p>
        {items(columns["tool"])}
      </div>
      <div>
        <p class="footer-title">Guides</p>
        {items(columns["guide"])}
      </div>
    </div>
    <div class="footer-base">
      <p>Notes updated {DATE_LABEL}. <a href="/disclosure/">Affiliate disclosure</a>.</p>
      <p>© {DATE_ISO[:4]} Krokobyte. Jason Marcial.</p>
    </div>
  </div>
</footer>"""


def render(page: dict, footer_html: str) -> str:
    robots = ""
    canonical = ""
    social = ""
    json_ld = ""
    if page.get("noindex"):
        robots = '<meta name="robots" content="noindex">\n  '
    else:
        canonical_url = SITE + page["path"]
        canonical = f'<link rel="canonical" href="{canonical_url}">\n  '
        social = f"""<meta property="og:title" content="{attr(page["title"])}">
  <meta property="og:description" content="{attr(page["description"])}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Krokobyte">
  <meta property="og:locale" content="en_US">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{attr(page["title"])}">
  <meta name="twitter:description" content="{attr(page["description"])}">
  """
        json_ld = ld({"@context": "https://schema.org", "@graph": page["graph"]})
    description = (
        f'<meta name="description" content="{attr(page["description"])}">\n  '
        if page["description"]
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(page["title"])}</title>
  {description}{robots}<meta name="theme-color" content="#10281c">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/css/styles.css">
  {canonical}{social}{json_ld}
</head>
<body>
{header(page["path"])}
<main id="content">
  <div class="wrap">
{page["body"]}
  </div>
</main>
{footer_html}
<script src="/js/nav.js"></script>
</body>
</html>
"""


def destination(path: str) -> Path:
    if path == "/":
        return ROOT / "index.html"
    if path == "/404.html":
        return ROOT / "404.html"
    return ROOT / path.strip("/") / "index.html"


def write_redirects() -> None:
    lines = [
        "# Affiliate exits for Krokobyte.",
        "# Each rule is a temporary 302 to the vendor's official homepage.",
        "# Do not invent affiliate IDs or tracking parameters.",
        "",
    ]
    for tool in TOOLS:
        lines.append("# TODO: replace with affiliate URL")
        lines.append(f"/go/{tool['slug']} {tool['site']} 302")
        lines.append("")
    (ROOT / "_redirects").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_headers() -> None:
    text = """# Security headers for the static site.
# script-src allows inline JSON-LD. Pages do not include user-generated HTML.
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self'; img-src 'self' data:; font-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'self'
  Cache-Control: public, max-age=3600

/css/*
  Cache-Control: public, max-age=604800

/js/*
  Cache-Control: public, max-age=604800

/favicon.svg
  Cache-Control: public, max-age=604800
"""
    (ROOT / "_headers").write_text(text, encoding="utf-8")


def write_robots() -> None:
    text = """User-agent: *
Allow: /

Disallow: /go/

Sitemap: https://krokobyte.com/sitemap.xml
"""
    (ROOT / "robots.txt").write_text(text, encoding="utf-8")


def write_sitemap(pages: list[dict]) -> None:
    urls = []
    for page in pages:
        if page.get("noindex"):
            continue
        urls.append(
            "  <url>\n"
            f"    <loc>{SITE}{page['path']}</loc>\n"
            f"    <lastmod>{DATE_ISO}</lastmod>\n"
            "  </url>"
        )
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(body, encoding="utf-8")


def main() -> None:
    pages = [home_page()]
    pages.extend(category_page(category) for category in CATEGORIES)
    pages.extend(tool_page(tool) for tool in TOOLS)
    pages.extend(
        [
            guide_crm(),
            guide_jobs(),
            vs_hubspot(),
            vs_email(),
            starter_page(),
            disclosure_page(),
            about_page(),
            privacy_page(),
        ]
    )
    for page in pages:
        length = len(page["description"])
        if not 70 <= length <= 170:
            raise SystemExit(f"{page['path']} description length {length}: {page['description']}")
    missing = not_found_page()
    footer_html = footer(pages)
    for page in pages + [missing]:
        target = destination(page["path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page, footer_html), encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT)}")
    write_sitemap(pages)
    write_redirects()
    write_headers()
    write_robots()
    print(f"{len(pages)} indexable pages")


if __name__ == "__main__":
    main()
