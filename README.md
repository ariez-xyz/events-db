# Events DB

## Problem Statement

Maintain an up-to-date database of local events and nightlife, with as detailed information as possible:

1. Local venues ('cold' data):

* Opening hours
* Address
* Contact info

2. Events (hot, time- and venue-dependent):

* Which DJs? What genres?
* Cover/entry fee
* Specials, e.g.: 
	* discounts/happy hour
	* free entry until 10pm
	* drink specials
	* ladies' night
	* theme parties
	* etc.



## Approach

### High level overview

First step is cold information (rarely changing)

1. Discover venues. (Start with manual curation, automate later)
2. Find website and basic info -> Maps API, web search agent
3. Initial crawl -> Firecrawl whole site, map it: classification/tagging of relevant pages

This gives us a 'sitemap' for each venue (basically answering: what information does the website contain and on which pages?)

With this, we can extract further cold info (write a description, the menu, ...) and retrieve hot info in a focused way:

1. Periodically fetch only the program subpages
2. Use LLM to extract info in machine-readable JSON

### Implementation

LLMs are used in two places: mapping the initial crawl, and extracting events.

* Version control prompts. 
* Write an eval suite (e.g. testing whether the LLM correctly tags known examples of drinks menus, parses program pages correctly, etc)

### Beyond crawling

Crawling shouldn't be the only way to get events. Websites aren't always maintained. 

-> Use multiple sources.

* Integrate any existing APIs or databases for local events
* Allow venue owners to directly update events.
* For each venue in cold info, periodically scrape their website
* Scrape ticket shop sites
* Ingest email newsletters (how?)
* Crowdsourcing (users can submit events and correct errors)


### Questions

* Which existing event APIs/DBs/even apps are out there?
	* possibly https://mindtrip.ai/chat/5218587?ref=at-VF5p2qg6
* Is it realistic to have venue owners push updates to us? What's a good mechanism? Whatsapp chatbot?
* Websites are often very outdated or change randomly 
	* Omalleys has stuff from like 2019
	* sodaclub.cc suddenly login walled
* How to do scraping?
	* Firecrawl seems a very strong option. Can start with local deployment and use managed subscription to scale, 15-300eur per month to crawl 3k-500k pages. It spits out Markdown directly.
	* Scrapy also works well, but is more manual and harder to scale because we would need to handle hosting. It might be cheaper
	* LLM with 'computer use'? Probably slow, unreliable, and expensive?
* How to map scraped content to DB schema?
	* Use LLMs.
* How often do we need to fetch updates?
	* Somewhere between daily and weekly?
	* Or can we use the sources in the DB schema? Every day for all passed events re-crawl the source page and search for new entries?
* Events are often posted only to social media (i.e. Facebook or Instagram) which cannot be scraped easily. Wat do
* Events may not be associated with a known venue. Example: KHJ board game night, ÖH parties, underground raves.
	* Ingest email newsletters. Crowdsourcing for underground events.
* What should the DB schema look like?
	* Include sources for everything (where does it say that entry is 15eur, ...)
	* don't forget about timezones
	* How to do deduplication?

