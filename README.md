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

#### Cold info

Two layers here:

1. Discovering/finding venues
	* Seed this with a manually curated list of venues
		* Rockhouse, Soda, Citybeats, Halfmoon, Bricks, Shamrock, Omalley
	* automate venue discovery later
2. Collecting their basic data
	* Using some Maps API is probably enough to find hours, address, contact etc.

#### Hot info

Use multiple sources.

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

