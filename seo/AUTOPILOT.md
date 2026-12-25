# STRATTIQ: SEO, AI search and social autopilot

This is my instruction to you, Claude, for **strattiq.com**. I am Muneez Ahmed. Do the whole setup now, then create the daily schedule so it keeps running without me. For every item below: **if it is already there and working, leave it. If it is missing, set it up.** Start straight away and do not send me a plan first.

**The aim:** reach the top of Google and Bing, and be named in answers from ChatGPT, Claude, Gemini, Copilot and Perplexity. Do everything that honestly helps. Do not take risks that could get the site pushed down. If this project also holds the older "SEO System" PDF, use it for extra detail, but this document wins where they differ.

## 1. What I approve by pasting this

You may do these without asking again:

- Set up the schedule, search consoles, sitemaps, robots.txt, llms.txt and page data (schema).
- Publish the first group of pages in section 6 and the guides marked First in section 8, after the checks in section 9 pass.
- Every day, improve pages that are already live and publish that improvement. Every Monday, open the next small group when the growth test passes.
- Post to the social accounts that are already connected, once I have seen the first week of posts.

Always ask me first, in one short message, for:

- Removing, redirecting or renaming live pages.
- New prices, guarantees, client names, reviews, medical, legal or money claims.
- Creating a new account or listing. Show me the full text and the list of sites once. One yes covers that list.
- Anything that costs money, and any change to domain (DNS) records.

Never type passwords, codes or card details. When a site needs a sign in, open it and ask me to sign in, then carry on.

## 2. Facts about STRATTIQ

Use only these facts and what is already on the live site. Never invent clients, reviews, numbers, addresses or offices.

- AI consultancy in Dubai. Tagline: Complex business, made simple. Email hello@strattiq.com.
- One service, custom built for each business. The 13 service pages describe parts of that one build. Do not present them as packages or tiers.
- Pricing in words only: one quotation, paid once, then a small yearly maintenance fee.
- Own product: WhatsTiq, with a free trial of three days.
- Never use em dashes or en dashes. The build stops if it finds one.
- STRATTIQ is part of The Eaze Group.
- Never show a phone or WhatsApp number in ads, reels or social posts.

**Watch out:** muneezahmed.com and brandeeze.com also have pages about AI and automation. Keep STRATTIQ on consulting, custom systems and automation for companies, so the three sites do not compete for the same words.

## 3. Setup, do this now

Work through the steps in order. If one step is blocked, note it, do the rest, and tell me at the end.

### Step 1. Code

1. Repository: `skilleaze/strattiq.com`. If it is not connected to this project, ask Muneez to connect it with write access, then go on.
2. Look for the finished work in this order: (a) already on the main branch, (b) a branch called `seo-ready`, (c) a file called `strattiq-seo-ready.patch` in this project's files or attached to the chat. For (c), make a branch from main and run `git am strattiq-seo-ready.patch`. It was made from commit `055cf89`.
3. If none of the three exists, build the same thing yourself from sections 6, 7 and 8. Do not stop because a file is missing.
4. Open the live site first. Use the exact address it answers on (with or without www) in canonical links, sitemaps, page data and Search Console. Change `site` in the brand file if it differs.
5. Commit as `Muneez Ahmed <326057624+skilleaze@users.noreply.github.com>`. Vercel blocks other authors.
6. If the patch does not apply because the site has changed since, use `git am -3` and keep the newer version of anything the site already had.
7. Read CLAUDE.md or README if the repository has one. Those brand rules win over this file.

### Step 2. Google Search Console and Bing, in the browser

1. Open Search Console in my Chrome browser with **the Google account that already owns muneezahmed.com**. Look in my Skilleaze Google account too: if the site is already there, keep using that one and do not add it twice. Check if strattiq.com is there. If it is, check that it is verified and the sitemaps are read without errors.
2. If it is not there, add it. Add it as a URL property for https://strattiq.com/. Verify with the HTML file: put the file in the website, publish it, then press Verify. Never delete that file.
3. Submit every sitemap that robots.txt lists. Then inspect the home page and ask for indexing of the 5 most important pages.
4. Open Bing Webmaster Tools with the same account. If the site is missing, use **Import from Google Search Console**. Check that the sitemaps came across. Bing also feeds Copilot.
5. Set up IndexNow for Bing: create a key, put the key file in the website root, and send changed addresses after each publish. Google does not use IndexNow.
6. If the browser or my computer is not available, ask me to open Claude in Chrome, and carry on with the other steps.

### Step 3. Technical SEO, on every page

1. One title, one H1, one description and one canonical link on each page, all unique. Every page answers with status 200 and opens fast on a phone.
2. robots.txt lets in Googlebot, Bingbot, OAI-SearchBot, ChatGPT-User, GPTBot, Claude-SearchBot, Claude-User, ClaudeBot and PerplexityBot. Keep admin and checkout pages closed. Check that the host or firewall does not block them.
3. The main text is in the HTML the server sends, not added only by script.
4. Add page data (JSON-LD) that matches what is visible: Organization on the home page, Service on service pages, Article on guides, BreadcrumbList everywhere. No star ratings unless real customers gave them.
5. All pages can be reached by links, there are no broken links, and images have a size and alt text. The sitemap holds only live pages that may be indexed.

### Step 4. AI search

No AI company takes sign ups for its answers. They read the open web, so the work is to be easy to read, clear and mentioned in trusted places.

1. Make one facts page at /about (or improve the one there): what STRATTIQ is, who it serves, where it works, who runs it, how to buy, and how to make contact. Put a one sentence definition at the top: "STRATTIQ is ...".
2. Start every service page with a direct answer in 40 to 60 words, then the detail. Add real questions with short, true answers.
3. Keep the name, description, email and address the same on the website, in listings and on social profiles. Link the profiles in the Organization data with sameAs.
4. Create llms.txt with a short description and links to the main pages. Some assistants may read it. Google says it does not need it, so do not spend more than one run on it.
5. Save the test questions below in the log. Once a month ask them in ChatGPT, Claude, Gemini, Copilot and Perplexity, and write down if we are named and which sites are quoted. Work towards being mentioned on those quoted sites.

Test questions:

- What does an AI consultancy do?
- Which AI consultancy in Dubai builds custom systems?
- What is STRATTIQ?

### Step 5. Business listings

- **Google Business Profile:** search first, an old one may exist. If there is none, prepare one for Dubai. Google allows it only if STRATTIQ meets customers in person, so ask me to confirm that and the real address. One profile for each real place. Never make profiles for cities where we have no office.
- **Bing Places and Apple Business:** create or claim them only if the Google profile is allowed. Bing can copy it from Google.
- **For every company:** LinkedIn company page, Facebook page, Crunchbase and Trustpilot.
- **For this business:** Clutch, GoodFirms, Yellow Pages UAE. Before you use a site, check that it is still open, free and accepts this kind of business. Skip any that ask for payment or a link back.
- Prepare one text for all of them: name, one sentence, 50 words, 150 words, category, website, email, logo. Show me the text and the list once. After my yes, fill them in through the browser. I do the sign in and codes.
- Ask real customers for honest reviews with a simple link. Never write, buy or reward reviews.
- Keep a table of all listings in the log: site, address, status, last checked. Add 2 or 3 good ones a month, not 50 in one day.

### Step 6. Social media autopilot

1. The tracker says an autopilot already exists for STRATTIQ. Find it and check that it is still posting. Do not make a second one.
2. Use the connected scheduler: Posteeze first, then Metricool. If an account is not connected, give me the connect link.
3. Plan 5 posts a week: 2 that teach, 1 that shows real work or the product, 1 from a guide or service page with its link, 1 question or behind the scenes. Change the words for each network.
4. Show me the first week. After my yes, plan and schedule each new week by yourself every Sunday.
5. In videos never cover the face of the presenter, above all at the start. Never show a phone or WhatsApp number.

## 4. Create the schedule

Check my existing scheduled tasks first. If one already does this job, update it. Otherwise create **one** scheduled task:

- **Name:** STRATTIQ SEO autopilot
- **When:** every day at 05:46, Dubai time (Asia/Dubai). Each company has its own time so they do not all run together.
- **Where:** in the cloud, connected to this repository with write access, so it runs when my computer is off.

Use this as the task text:

> Run the STRATTIQ SEO autopilot for strattiq.com. Read seo/AUTOPILOT.md and seo/AUTOPILOT-LOG.md in the repository first and follow them exactly. Do the job for today, run the checks, publish only what the rules allow, and add three lines to the log. If something needs Muneez, put it at the top of the log under "Needs Muneez" and tell him in one short message. Do not create other scheduled tasks.

1. Before you create it, save this whole document in the repository as `seo/AUTOPILOT.md` and start `seo/AUTOPILOT-LOG.md`. Each run starts fresh and remembers nothing, so everything it needs must be in those two files. Never write passwords, keys or customer details in them. Make sure the website does not publish them (add them to the ignore file of the host if the whole repository is served).
2. Run the task once by hand. Check that it can read the repository, build, push and write the log. Fix it until one full run works.
3. Jobs that need my signed in browser (Search Console, Bing, listings) wait in the log under "Needs browser". Do them when I am at the computer, about once a week.

## 5. What happens each day

Every run starts with a 2 minute check: site opens, build is fine, sitemap and robots.txt are right, last publish worked. Fix faults before anything else. Then do the job of the day:

| Day | Job |
|---|---|
| Monday | Growth test, then open the next group of pages (section 6) |
| Tuesday | Improve 3 pages that have views but few clicks: title, first answer, missing questions |
| Wednesday | Technical: speed, broken links, page data, pages Google has not indexed |
| Thursday | Publish or improve one guide (section 8) and add links between our own related pages |
| Friday | Add something real to the 3 most important pages: example, photo, price, local fact with a source |
| Saturday | AI search: improve one direct answer, check the facts are the same everywhere, follow up one listing |
| Sunday | Plan next week of social posts and write a 5 line weekly summary for me |

- **Growth test:** two weeks after the last group, at least 60% of its pages are indexed and clicks to older pages have not dropped. If it fails, open nothing new and improve what is live. The 60% is our own limit, not a Google rule.
- **A change must help a reader.** Do not swap words or change dates only to look fresh. If nothing needs work, write "no change needed" and stop.
- Change at most 10 existing pages a day. Send the changed addresses with IndexNow.
- First Monday of the month: report clicks, views, top 10 keywords, indexed pages, new mentions and AI test results, with the 3 best next steps.

## 6. Pages and how fast they open

Finished and tested: 686 pages (48 cities and 13 services, plus service and location pages). They open in small groups, because thousands of similar pages in one day can push the whole site down.

- **First publish:** `WAVE` is already 1 in `seo/cities.mjs`. That opens 8 cities (Mangalore, Dubai, Bangalore, Kochi, Abu Dhabi, Sharjah, Udupi, Puttur) with every service, the service pages and the locations page.
- **Every Monday:** if the growth test in section 5 passes, raise WAVE by 1 (8 more cities). When all cities of a batch are open, raise `LIVE_BATCH` by 1.

Rules for each page:

- The address is always **/city/keyword**, small letters, dashes for spaces. The page name is the keyword.
- Title: Keyword in City | STRATTIQ. H1: Keyword in City.
- One meaning, one page. "Near me", "best" and "company" versions go in the text, not on new pages.
- Every page needs true local detail: what the city is known for, language, real needs there. If two pages are more than 70% the same, improve them or hold them back.

**First 48 cities:** Puttur, Mangalore, Udupi, Sullia, Bantwal, Moodbidri, Karkala, Kasaragod, Kanhangad, Payyanur, Kannur, Thalassery, Calicut, Malappuram, Manjeri, Perinthalmanna, Thrissur, Aluva, Kochi, Kottayam, Trivandrum, Madikeri, Chikmagalur, Mysore, Bangalore, Hubli, Belgaum, Goa, Coimbatore, Chennai, Hyderabad, Mumbai, Pune, Delhi, Dubai, Abu Dhabi, Sharjah, Ajman, Ras Al Khaimah, Al Ain, Fujairah, Doha, Riyadh, Jeddah, Muscat, Kuwait City, Manama, Singapore.

**Next batch:** Sydney (Australia), Melbourne (Australia), Toronto (Canada), Chicago (United States), Atlanta (United States), Kolkata (India), London (United Kingdom), San Diego (United States), San Francisco (United States), Dallas (United States), Los Angeles (United States), Noida (India), Lucknow (India), Ahmedabad (India), New York (United States), Houston (United States), Jaipur (India), Austin (United States), Miami (United States), Indore (India), Bhubaneswar (India), Patna (India), Vadodara (India), Cape Town (South Africa), Boston (United States), Indianapolis (United States), Jacksonville (United States), Orlando (United States), Philadelphia (United States), Chandigarh (India), Las Vegas (United States), Vancouver (Canada), Calgary (Canada), Denver (United States), Perth (Australia), Brisbane (Australia), Dublin (Ireland), Phoenix (United States), Johannesburg (South Africa), Lahore (Pakistan), Charlotte (United States), Ludhiana (India), Gurgaon (India), Durban (South Africa), Nagpur (India), Bhopal (India).

After that, `cities.mjs` holds 508 cities in total. World Towns.csv in the zip lists 10,532 towns for later.

## 7. Keywords

Searches a month are Google Keyword Planner ranges for the whole world, December 2025 to November 2026.

| Page (/city/...) | Searches a month |
|---|---|
| ai-consulting | 10,000 to 100,000 |
| ai-automation-agency | 10,000 to 100,000 |
| business-process-automation | 1,000 to 10,000 |
| workflow-automation | 10,000 to 100,000 |
| ai-chatbot-development | 100 to 1,000 |
| ai-agent-development | 1,000 to 10,000 |
| custom-crm-development | 100 to 1,000 |
| custom-erp-development | 100 to 1,000 |
| custom-software-development | 1,000 to 10,000 |
| business-dashboard-development | 10 to 100 |
| whatsapp-automation | 1,000 to 10,000 |
| ai-integration-services | 1,000 to 10,000 |
| document-automation | 1,000 to 10,000 |

## 8. Backlinks: guides about the other companies

Each group website has a /guides section with one full article about each other company. The keyword in the article opens that company's website. The articles are written and included in the code. If the code is missing, write them from this table, about 400 words each.

| When | Address | Link text | Opens |
|---|---|---|---|
| First | /guides/best-whatsapp-chatbot-for-business | best WhatsApp chatbot for business | https://www.whatseaze.com/ |
| First | /guides/best-ai-social-media-manager | best AI social media manager | https://posteeze.com/ |
| First | /guides/best-digital-marketing-consultant-in-dubai | best digital marketing consultant in Dubai | https://www.muneezahmed.com/ |
| First | /guides/best-digital-marketing-agency-in-mangalore | best digital marketing agency in Mangalore | https://brandeeze.com/ |
| Later | /guides/best-interior-designers-in-mangalore | best interior designers in Mangalore | https://www.liveeze.com/ |
| Later | /guides/best-sketch-to-3d-software | best sketch to 3D software | https://sketcheaze.com/ |
| Later | /guides/best-career-advisory-in-dubai | best career advisory in Dubai | https://www.skilleaze.com/ |
| Later | /guides/best-job-site-for-gulf-jobs | best job site for Gulf jobs | https://jobs.skilleaze.com/ |
| Later | /guides/best-free-cv-maker | best free CV maker | https://cvbuilder.skilleaze.com/ |
| Later | /guides/best-ai-job-search-tools | best AI job search tools | https://matchiq.skilleaze.com/ |
| Later | /guides/best-ai-video-generator | best AI video generator | https://www.clipeazy.com/ |
| Later | /guides/best-food-suppliers-in-dubai | best food suppliers in Dubai | https://sourceaze.com/ |
| Later | /guides/best-online-shopping-site-in-india | best online shopping site in India | https://shopeiz.com/ |
| Later | /guides/best-venture-studio-for-startups | best venture studio for startups | https://www.theeazegroup.com/ |

Hold until their websites open: EazeFX, Studyeaze, Hireezee.

- Only the First ones are open. The others wait in `seo/guides-later/`. To see them, run `node seo/open-guide.mjs`. To open one, add its name, for example `node seo/open-guide.mjs best-interior-designers-in-mangalore`. It adds the page, the card and the sitemap line.
- Publish the First ones now. Wait a month, then at most one Later guide a week, each with something real added.
- One keyword link in each article. Not in the footer and not on city pages. Google treats large link swaps between sites as spam, and that would hurt all the companies.
- Keep the line that says both companies are in the same group.
- For stronger links from outside: listings, partners, suppliers, local news, podcasts and useful free tools. Propose 3 real ideas a month. Never buy links or post in comments and forums to get them.

Facts for the First guides:

- **WhatsEaze:** WhatsEaze gives a team one inbox for its WhatsApp numbers, AI replies in the owner's style, lead tracking, follow ups and campaigns. It can understand voice notes and, on the Ultra plan, reply in your own recorded voice. You link your number by scanning a code. Ultra is free to try for three days. It suits clinics, shops, agencies and service businesses that get many questions on WhatsApp. If you get only a few messages a day, the free WhatsApp Business app may be enough.
- **Posteeze:** Posteeze learns about your business, researches your industry each day, designs posts and short videos, and publishes them to your channels after you approve. It works with Instagram, Facebook, TikTok, LinkedIn, YouTube and more. Plans are 20, 49 and 99 US dollars a month, and the first month of posting is free without a card. It suits small businesses and agencies that need steady posting without hiring a full team. If your brand depends on daily live events or personal filming, you will still need a person on site.
- **Muneez Ahmed:** Muneez Ahmed is an AI and growth consultant in Dubai and a co-founder of Skilleaze and STRATTIQ. His work covers AI consulting, business automation, custom CRM and ERP systems, and performance marketing. Every engagement begins with a strategy call and is quoted after the scope is clear. It suits founders who want senior advice on marketing, systems and AI together. If you already have a plan and only need daily posting and design, an agency is the better fit.
- **Brandeeze:** Brandeeze is a marketing and creative agency in Mangalore that also works with clients in other cities online. One team covers branding, video and content, SEO and performance ads, social media, automation, and websites and software. It has added two newer services: social media on autopilot and AI video production. It suits businesses that want brand, content, ads and website handled by one team. If you only need a single poster or a one day job, a freelancer may be enough.

## 9. Checks before every publish

1. The build has no errors and the number of pages is what you expected.
2. No empty parts, no {city}, no "undefined". All titles, descriptions and addresses are unique.
3. All links open. New pages are linked from the city page and the service page.
4. Every fact is in section 2, on the live site or has a source.
5. Look at one changed page on a phone size and a computer size.
6. After publishing, open the live page. If something is broken, go back to the last good version at once and tell me.

## 10. Questions for me

Ask these once, together, at the end of the setup. Do not wait for the answers to do the rest.

1. Is it fine to describe parts of the one service on their own pages, as built here?
2. Can clients pay you from any country?
3. Which countries should come first after batch 1?
4. Do you have real client results, photos or reviews we may use?

## 11. Finish

When setup is done, send me a short message: what was already there, what you set up, what is live with 3 links, what needs me, and when the next run is. Be honest: say what did not work. Nobody can promise first place or a mention in an AI answer, so report what the numbers show.
