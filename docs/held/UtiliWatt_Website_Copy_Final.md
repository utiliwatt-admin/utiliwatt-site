# UtiliWatt website copy

**For GG and Claude · 18 December 2026 · English · Staging**

Replace the corresponding strings as a set. Keep the latest S08 and S09 layouts. Lines in blockquotes are implementation notes. Table entries under “Copy” are customer-facing. Keep the product captions in the S04 package and the four weather examples in the S05 package. Neither needs a second description.

## S01 · Hero and trust strip

| Placement | Copy |
|---|---|
| Headline | Power goes out. Your life goes on. |
| Supporting line | Home battery backup for Massachusetts homes. |
| Address label | Your home address |
| Address hint | See your results before giving us a phone number. |
| Primary action | Check My Incentives |
| Location action | Use my location |

> Keep the break between the two headline sentences. Keep Call and Text in the action bar. Remove the extra “Prefer to talk?” sentence where those controls are already visible. Use a single visible line for each benefit and keep the existing icons.

| Icon | Copy |
|---|---|
| Bolt | Automatic switchover on supported systems |
| Key | You own your system from installation day |
| Sun | Solar is optional |
| Pin | Based in East Bridgewater and Dedham, MA |

> The key line is the only ownership claim. Remove the separate benefit descriptions and the repeated base locations from the landing-page footer. Keep legal contact details on the policy pages.

## S02 · Load selection

| Placement | Copy |
|---|---|
| Heading | What should stay on? |
| Instruction | Choose the equipment you rely on during an outage. You can change your choices later. |
| Action | Plan my backup |
| Medical selection only | Keep a separate emergency plan for medical equipment. A home battery cannot replace life-safety support. |

> Keep the nine existing load names. Show the safety message at the active point of selection. Use the same component in the planner. Replace its duplicate introductory paragraph with the live selection count. Do not suppress safety warnings in a separate result or receipt when they are needed there.

## S03 · How home backup works

> Retain the two control groups and one inline energy-light.svg. Use the active caption as the sole explanation. Remove the permanently visible outage list and its duplicate accessible description. Keep the SVG title and update its description and the live region from the same state record. Announce changes once. No automatic motion on page load.

| Grid | Solar | Copy |
|---|---|---|
| On | Off | The grid powers your home. In this example, your battery is ready for an outage. |
| On | On | Solar powers your home and charges the battery with surplus energy. The grid is available if needed. |
| Off | Off | The gateway disconnects your home from the grid. Stored energy supplies your selected circuits until the usable charge runs out. |
| Off | On | Your home stays isolated from the grid. Solar powers selected circuits and charges the battery with any surplus it can store. |

> Show only for the solar states, beneath the illustration.

These examples assume enough sunlight and compatible controls.

## S04 · Equipment

**Explore battery systems**

Kilowatts (kW) measure how much power a system can deliver at once. Kilowatt-hours (kWh) measure how much energy it stores.

> Use the five supplied HTML card faces. Keep model data, measurement basis, source and verification date tied to the catalog. State a component requirement once per card. If the tag already names the required component, the expanded list should add only model-specific details. Preserve complete information in the separate comparison view.

Equipment images are not to scale.

## S05 · Seasonal panel

> Use the supplied seasons.html as the sole source for the heading, tab labels, seasonal copy, image descriptions and illustration label. Remove the old four paragraphs from content.py. Keep the season keys for date selection.

## S06 · Installation

**Where the battery goes**

| Placement | Copy |
|---|---|
| Garage | A garage can shelter the equipment from weather and shorten the wiring run to your electrical panel. |
| Exterior | An outdoor-rated unit can save indoor space when a suitable wall is available. |
| Checklist heading | What we check on site |
| Service | Clear access to the shutoff and equipment |
| Parking | Space to park and open car doors |
| Openings | Required distance from doors and windows |
| Drainage | A mounting area away from standing water |
| Note | The location must meet local code and the manufacturer’s installation requirements. |

> Keep “Illustrative scene” on each active placement. Use the safety note in FAQ 8 wherever the planner asks for panel information.

## S07 · Coverage levels

**How much of your home needs backup?**

| Level | Copy |
|---|---|
| Essential | Start with a few circuits for the refrigerator, lights, router and heating controls. |
| Expanded | Add larger loads, such as a well pump or a room air conditioner. |
| Whole-Home | Plan for the full panel. A load assessment determines which appliances can run together. |

> Keep the heading ID and existing navigation targets. Remove the ownership checklist, its empty container and the old introduction. Keep the 1–2–3 markers decorative. They do not indicate battery count or runtime. These are planning examples. Label the section “Backup options” wherever a navigation label is needed.

## S08 · Six steps

**From your address to a working battery**

| Step | Responsible party | Title | Copy |
|---|---|---|---|
| 1 | You | Tell us about your home | Enter your address and tell us what you need during an outage. |
| 2 | UtiliWatt | Review your options | We suggest a backup level and identify programs that may apply to your home. |
| 3 | UtiliWatt | Get a written quote | After reviewing your panel, we itemize the equipment, labor and fees. You see the total and when the offer expires. |
| 4 | Installing contractor | Install and inspect | An independent licensed electrical contractor obtains the permit and installs the system. A local inspector checks the work. |
| 5 | Utility and installer | Activate backup | Your installer turns the system on after any required utility approval. |
| 6 | UtiliWatt | Set up monitoring | We help you use the app and apply for eligible programs. |

Timing varies with the work your home needs and local review schedules.

> Keep each owner above its title. Step 3 is the only general quote promise. Step 4 is the only installer responsibility statement. Step 6 owns app setup and enrollment assistance. Do not repeat the sequence in the footer, FAQ or contact panel.

## S09 · Commitments

**What you can expect from us**

| Group | Copy |
|---|---|
| Communication | One project contact keeps you updated. |
| Communication | Dated milestones show what happens next. |
| Before you decide | You have time to review the proposal without pressure to sign that day. |
| Before you decide | You know who will come to your home before work begins. |
| Project records | You receive a copy of each filing we make for you. |
| Project records | We organize your warranty documents and explain the coverage. |
| After activation | We check in to see whether monitoring is working. |
| After activation | We explain how to request service if an alert appears. |

> Replace the entire old list with these eight items in four groups. Preserve the current card IDs and badge icons. Keep the credential slot conditional. Retire the old 14- and 16-item counts. GG must confirm the service commitments, especially check-ins and service guidance, against the operating agreement before posting. Do not add a response deadline.

## Incentives, communities and contact

| Placement | Copy |
|---|---|
| Incentives heading | Massachusetts battery incentives |
| Program distinction | These offers cannot be combined. |
| Eligibility note | Your utility and the program administrator confirm eligibility. |
| Communities heading | Some of the Communities We Serve |
| Communities link | Don’t see yours? Check your address |
| Contact heading | Talk to our local team |
| QR label | Add our contact |
| Download action | Save contact |

> Keep verified values and their qualifications inside their respective program records only. Keep the specific application disclaimer at the point of inquiry. Avoid a second generic disclaimer beneath the cards. Preserve the 15 city destinations. Contact links use +1 781-375-1507 and info@utiliwatt.com. Show the social row once in the footer. Keep the same primary action wherever a return to the single planner is needed.

## FAQ · Straight answers

> Preserve the existing question IDs and topic filters. Questions that revisit an earlier topic add a different decision, example or limitation. For a section reference, use the named link in the last column rather than copying the target paragraph. Use the corresponding homepage anchor if a city page lacks the target.

| ID | Question | Copy | Related destination |
|---|---|---|---|
| 1 | What affects the cost? | Battery capacity, electrical upgrades and the distance between components can all affect cost. | #steps |
| 2 | How long will backup last? | A full battery lasts longer when fewer appliances run. The charge remaining when the outage starts also matters. | |
| 3 | How does a battery recharge without solar? | It can recharge from the grid when utility power is available. | #how-it-works |
| 4 | Can I run heating or air conditioning? | A blower and a large heat pump have very different power needs. Check the startup and running requirements for your model. | |
| 5 | How many batteries will I need? | The answer depends on both your peak demand and how many hours of backup you want. | #systems |
| 6 | Can I charge my EV during an outage? | Some systems support limited EV charging. Delaying a charge can leave more energy for a well pump. | #protect |
| 7 | Why can nearby homes get different incentive results? | A street can cross a program boundary. Two neighbors may also have different utilities or equipment. | #incentives |
| 8 | What should I prepare for a site visit? | Identify the electrical panel and any equipment you want the installer to look at. Leave all covers in place. | #installation |
| 9 | How can I check the installer’s credentials? | Ask for the electrician’s name and license number so you can verify them with the state. | #steps |
| 10 | What if I sell my home? | Before closing, check whether financing, warranty registration or program enrollment requires action. | |
| 11 | What does the warranty cover? | Coverage varies by model. Check the warranty period, capacity limits, exclusions and whether labor is included. | |
| 12 | What should I ask before signing? | Ask which circuits will be backed up, what could change the scope and who handles service after installation. | |
| 13 | Is financing available? | Contact us to check which options are available for your project. | #contact |
| 14 | Does a battery need maintenance? | Follow the maintenance and software guidance for your model. | |
| 15 | What happens to my information? | We use your details to prepare your plan and respond to your requests. Our Privacy Policy explains how we use and share them. | privacy-policy.html |

> Keep the privacy answer in the shared facts source used by the FAQ. Link the words “Privacy Policy” once. Topic 6 now addresses EV charging because the Whole-Home panel already answers the coverage question. Topic 9 replaces the duplicated description of the installer. Retain all existing category counts and update any generated FAQ structured data from these same records.

## Planner and policy alignment

> These are proposed interface strings for the reviewed human-callback flow. They do not approve legal documents or enable a messaging channel. Use them only when the corresponding behavior is implemented. Keep the on-screen plan accessible without submitting a contact request.

| Placement | Copy |
|---|---|
| Before the address result | Checking your address does not start a utility application or enroll you in a program. |
| Optional callback heading | Would you like a call about your plan? |
| Callback request | I ask UtiliWatt to call me at the number above about this plan. |
| Submit action | Request a call |
| Saved request | We received your request. Your reference number is {reference}. |
| Failed request | We couldn’t save your request. Try again or call us. |
| Document safety | Please don’t text your full electric bill, account number or payment details. |

> Use the reference only on confirmed storage. Do not promise notification delivery. Keep a voluntary callback separate from recurring SMS or automated marketing. Do not carry the combined automated calls/texts box into this flow. Coordinate any field changes with Codex before release, including client validation, consent versioning and server defaults. For any future service-text option use the separately reviewed and approved consent wording, opt-out and help instructions in the privacy and terms workstream. Do not remove required notices to meet an editorial length goal.

## GG acceptance

- Check one source and one placement for each general promise. Reject a paraphrase that repeats an earlier answer. Search the rendered page, expanded panels, wizard steps, hidden mobile/desktop variants and city templates.
- Retain repeated action labels, associated field labels, accessible control names and essential safety or legal notices where each interaction requires them. They are functional controls and disclosures.
- Confirm a single planner, six process steps, four commitment groups, eight unique bullets, three coverage levels and 15 FAQ entries. Keep only one visible diagram caption and one seasonal panel at a time.
- Test every control and submission twice on phone and desktop widths using staging data. Recheck the final page after any change. No publication is authorized by this handoff.
