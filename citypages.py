# City guides (2026-12-29): rankings computed from the same 50-city index
# the quiz uses (E/N/T/J scores 0-10 per city, budget/climate/vibe/car tags
# and descriptions mirrored from the live app data). Fit score = sum of the
# four dimension scores in the direction of the type, max 40. Personal quiz
# answers weight dimensions differently, so a personal #1/#2/#3 can differ.
import html, json

CITIES_RAW = [
('nyc', 'New York City', 'NY', 10, 8, 8, 8, 'high', 'four-seasons', 'fast', False, 'The center of the world. A concrete jungle for ambitious souls who thrive on diversity, 24/7 energy, and the pursuit of greatness.'),
('san-francisco', 'San Francisco', 'CA', 7, 10, 9, 5, 'high', 'mild', 'innovation', False, 'Where technology meets counter-culture. Perfect for visionary thinkers and disruptors who love fog, hills, and world-changing ideas.'),
('austin', 'Austin', 'TX', 9, 8, 6, 4, 'medium', 'hot', 'creative', True, 'Keep Austin Weird. A sunny sanctuary for live music lovers, techies, and free spirits who value creativity over corporate suits.'),
('seattle', 'Seattle', 'WA', 4, 9, 8, 7, 'high', 'rainy', 'academic', False, 'A moody paradise for introverted intellectuals. Coffee, rain, and cutting-edge tech create the perfect backdrop for deep thinkers.'),
('portland', 'Portland', 'OR', 3, 9, 3, 3, 'medium', 'rainy', 'chill', False, 'The capital of indie culture. If you value sustainability, niche hobbies, and a slow, intentional life, you’ve found your home.'),
('los-angeles', 'Los Angeles', 'CA', 9, 7, 4, 4, 'high', 'sunny', 'creative', True, 'The city of dreams and stardust. Ideal for those who want to live aesthetically, chase fame, and enjoy endless sunshine.'),
('chicago', 'Chicago', 'IL', 8, 6, 8, 8, 'medium', 'cold', 'fast', False, 'Big city hustle with Midwest heart. Famous for its architecture, deep-dish pizza, and a gritty, hardworking spirit.'),
('boston', 'Boston', 'MA', 5, 9, 10, 9, 'high', 'cold', 'academic', False, 'The brain of America. A historic hub for students and scholars who value intelligence, tradition, and crisp autumn leaves.'),
('denver', 'Denver', 'CO', 7, 6, 6, 6, 'medium', 'four-seasons', 'outdoorsy', True, 'The Mile High City. Perfect for active souls who want a balanced life between a booming downtown and the Rocky Mountains.'),
('miami', 'Miami', 'FL', 10, 4, 4, 3, 'high', 'hot', 'party', True, 'Neon lights and ocean breeze. A high-energy playground for extroverts who love nightlife, luxury, and vibrant international cultures.'),
('nashville', 'Nashville', 'TN', 9, 6, 4, 5, 'medium', 'mild', 'creative', True, 'Music City. A warm, southern hub for songwriters and socialites who believe every night should end with a live song.'),
('washington-dc', 'Washington', 'D.C.', 7, 8, 9, 10, 'high', 'four-seasons', 'fast', False, 'The seat of power. For the J-types who love structure, history, and being where the big decisions happen.'),
('new-orleans', 'New Orleans', 'LA', 8, 9, 3, 2, 'low', 'hot', 'chill', False, "A city with a soul. If you value magic, history, and a 'laissez-faire' attitude toward life, the Big Easy is calling."),
('charlotte', 'Charlotte', 'NC', 6, 5, 8, 9, 'medium', 'mild', 'business', True, 'The banking capital of the South. Clean, orderly, and professional—ideal for those building a steady career and a stable life.'),
('salt-lake-city', 'Salt Lake City', 'UT', 5, 5, 6, 8, 'medium', 'cold', 'outdoorsy', True, 'Orderly, clean, and surrounded by nature. A peaceful retreat for those who love winter sports and family-oriented communities.'),
('atlanta', 'Atlanta', 'GA', 8, 7, 7, 6, 'medium', 'hot', 'fast', True, 'The Hollywood of the South. A booming hub of Black culture, business, and lush green forests hidden within a city.'),
('san-diego', 'San Diego', 'CA', 8, 5, 5, 4, 'high', 'sunny', 'chill', True, 'The finest weather in America. For those who want the California lifestyle without the intense stress of LA or SF.'),
('minneapolis', 'Minneapolis', 'MN', 5, 7, 6, 7, 'medium', 'cold', 'chill', False, "Midwest nice with a high IQ. A city of lakes, progressive values, and people who aren't afraid of a little snow."),
('las-vegas', 'Las Vegas', 'NV', 10, 4, 6, 3, 'medium', 'hot', 'party', True, 'The ultimate playground. Perfect for thrill-seekers and those who believe life is a game meant to be played loudly.'),
('santa-fe', 'Santa Fe', 'NM', 3, 10, 4, 5, 'medium', 'mild', 'artistic', True, 'High desert magic. An artistic sanctuary for quiet souls, artists, and those captivated by earth tones and starry nights.'),
('boulder', 'Boulder', 'CO', 6, 9, 7, 5, 'high', 'four-seasons', 'outdoorsy', True, 'Where the mountains meet the mind. A highly educated, fitness-obsessed community for those who love hiking as much as philosophy.'),
('savannah', 'Savannah', 'GA', 6, 8, 3, 4, 'low', 'hot', 'chill', False, 'Hauntingly beautiful. Moss-draped oaks and gothic charm for those who appreciate slow walks and southern mysteries.'),
('raleigh', 'Raleigh', 'NC', 5, 8, 9, 8, 'medium', 'mild', 'academic', True, 'The Research Triangle. A booming, smart city for families and tech professionals looking for a clean, forest-filled suburbia.'),
('honolulu', 'Honolulu', 'HI', 7, 4, 4, 3, 'high', 'hot', 'chill', True, 'The Aloha spirit. For those who want to live where the world vacations—slow, tropical, and deeply connected to nature.'),
('pittsburgh', 'Pittsburgh', 'PA', 5, 6, 7, 6, 'low', 'four-seasons', 'business', True, 'The Steel City reborn. A gritty, authentic, and affordable hub for tech and healthcare workers who love sports and hills.'),
('asheville', 'Asheville', 'NC', 4, 9, 3, 4, 'medium', 'mild', 'artistic', True, 'A hippie haven in the Blue Ridge Mountains. Craft beer, drum circles, and mountain vibes for the soulful traveler.'),
('philadelphia', 'Philadelphia', 'PA', 7, 7, 7, 6, 'medium', 'four-seasons', 'fast', False, 'The City of Brotherly Love. Brutally honest, deeply historic, and perfect for those who want an East Coast lifestyle without NYC prices.'),
('detroit', 'Detroit', 'MI', 6, 7, 6, 4, 'low', 'cold', 'creative', True, 'Motor City grit. A playground for pioneers and artists looking to rebuild a legendary city from the ground up.'),
('dallas', 'Dallas', 'TX', 8, 5, 9, 9, 'medium', 'hot', 'business', True, 'Big D. Where business is king, the hair is big, and everything is oversized. Ideal for traditionalists and high-achievers.'),
('phoenix', 'Phoenix', 'AZ', 7, 4, 6, 7, 'medium', 'hot', 'business', True, 'Desert expansion. Sprawling, sunny, and business-friendly—a haven for those who never want to see another snowflake.'),
('st-louis', 'St. Louis', 'MO', 6, 5, 5, 7, 'low', 'four-seasons', 'chill', True, 'The Gateway to the West. A historic, affordable city with world-class parks and a quiet, steady pace of life.'),
('san-antonio', 'San Antonio', 'TX', 7, 4, 4, 8, 'low', 'hot', 'chill', True, 'Deeply historic and family-friendly. Famous for the River Walk and a strong sense of community and heritage.'),
('columbus', 'Columbus', 'OH', 6, 6, 6, 8, 'low', 'cold', 'academic', True, 'One of the fastest-growing cities in the Midwest. A smart, balanced city with a massive university influence.'),
('indianapolis', 'Indianapolis', 'IN', 6, 4, 7, 9, 'low', 'cold', 'business', True, 'The Crossroads of America. Clean, organized, and sports-obsessed. Great for those who value stability and order.'),
('madison', 'Madison', 'WI', 6, 8, 7, 7, 'medium', 'cold', 'academic', False, 'A liberal lake-town. Consistently ranked as one of the best places to live, perfect for smart, active, and community-minded souls.'),
('omaha', 'Omaha', 'NE', 5, 4, 7, 9, 'low', 'cold', 'chill', True, "Hidden wealth and quiet lives. A safe, high-quality-of-life city for those who don't need a coastline to be happy."),
('boise', 'Boise', 'ID', 5, 5, 6, 8, 'medium', 'four-seasons', 'outdoorsy', True, "The Pacific Northwest's best-kept secret. Safe, clean, and minutes away from world-class mountain biking and fishing."),
('burlington', 'Burlington', 'VT', 3, 10, 4, 4, 'medium', 'cold', 'outdoorsy', True, 'Small town, big ideals. A haven for progressive thinkers who want to live by the lake and work near the woods.'),
('charleston', 'Charleston', 'SC', 7, 4, 4, 8, 'medium', 'hot', 'chill', True, 'Polished southern charm. Cobblestone streets, world-class dining, and a deep respect for tradition and manners.'),
('richmond', 'Richmond', 'VA', 6, 8, 5, 5, 'low', 'four-seasons', 'creative', True, 'Historic but hip. A city of murals, river rapids, and a flourishing arts scene for the modern creative.'),
('providence', 'Providence', 'RI', 6, 9, 5, 5, 'medium', 'cold', 'artistic', False, 'The Creative Capital. With Brown University and RISD, it’s a smart, quirky city with great food and European vibes.'),
('anchorage', 'Anchorage', 'AK', 3, 5, 8, 6, 'medium', 'cold', 'outdoorsy', True, 'The Last Frontier. For the rugged individualist who wants to live among moose and mountains, far from the lower 48’s stress.'),
('tucson', 'Tucson', 'AZ', 4, 8, 6, 3, 'low', 'hot', 'chill', True, 'Desert soul. More laid-back and artistic than Phoenix, it’s a paradise for hikers, astronomers, and winter-avoiders.'),
('ann-arbor', 'Ann Arbor', 'MI', 6, 9, 9, 8, 'medium', 'cold', 'academic', False, 'A quintessential college town. Smart, vibrant, and packed with bookstores—ideal for the lifelong learner.'),
('reno', 'Reno', 'NV', 7, 5, 7, 4, 'low', 'four-seasons', 'outdoorsy', True, 'The Biggest Little City. Like a mini-Vegas but next to Lake Tahoe. Great for those who love gambling and skiing in the same day.'),
('bend', 'Bend', 'OR', 5, 7, 5, 4, 'medium', 'four-seasons', 'outdoorsy', True, 'The craft beer and mountain bike capital. For the P-types who just want to be outside and drink a great IPA.'),
('oklahoma-city', 'Oklahoma City', 'OK', 6, 3, 7, 9, 'low', 'hot', 'business', True, 'Modern cowboy culture. A fast-growing city that is incredibly affordable and remarkably friendly.'),
('memphis', 'Memphis', 'TN', 8, 6, 4, 4, 'low', 'hot', 'creative', True, 'Home of the Blues. Gritty, soulful, and historic—perfect for those who want authentic culture without the Nashville price tag.'),
('palo-alto', 'Palo Alto', 'CA', 5, 10, 10, 9, 'high', 'mild', 'innovation', True, "The heart of Silicon Valley. For the world's most serious thinkers and builders who want to live where the future is being coded."),
('santa-barbara', 'Santa Barbara', 'CA', 6, 6, 5, 5, 'high', 'mild', 'chill', True, 'The American Riviera. A stunning coastal escape for those who value beauty, slow living, and the perfect Mediterranean climate.'),
]

CITIES = [dict(zip(("id","name","state","E","N","T","J","budget","climate","vibe","car","desc"), r)) for r in CITIES_RAW]
BY_CITY = {c["id"]: c for c in CITIES}

def fit(c, t):
    return ((c["E"] if t[0]=="E" else 10-c["E"]) + (c["N"] if t[1]=="N" else 10-c["N"])
            + (c["T"] if t[2]=="T" else 10-c["T"]) + (c["J"] if t[3]=="J" else 10-c["J"]))

def ranked(t, n=5):
    return sorted(CITIES, key=lambda c: -fit(c, t))[:n]

def faq_schema(faqs):
    data = {"@context":"https://schema.org","@type":"FAQPage",
            "mainEntity":[{"@type":"Question","name":q,
                           "acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'

def faq_html(faqs):
    return "".join(f"<h3>{html.escape(q)}</h3><p>{a}</p>" for q,a in faqs)

BUDGET = {"low":"a lower-cost housing market by big-city standards",
          "medium":"a mid-range cost of living",
          "high":"a high cost of living you should budget for honestly"}
CLIMATE = {"hot":"hot summers","cold":"real winters","mild":"mild weather most of the year",
           "sunny":"long sunny stretches","rainy":"a rainy, grey season","four-seasons":"four distinct seasons"}


TYPE_CONTENT = {
"INTJ": dict(
 intro=[
  "INTJs do not move for the vibe. They move for the system: a city whose libraries, employers, transit and coffee shops quietly compound into a life that runs the way they designed it. The best cities for INTJs are therefore not the loudest or the trendiest — they are the places where competence is the local currency, where a deep-focus morning is normal rather than eccentric, and where nobody expects you to perform friendliness at the grocery store. When an INTJ lands in the right city, the change is not excitement. It is relief: the environment finally stops taxing the exact resources — attention, autonomy, long stretches of uninterrupted thought — that their best work runs on.",
  "Our ranking below comes from the same 50-city index behind the MBTI City quiz: every city carries E/N/T/J scores from 0 to 10, and an INTJ fit score adds the introverted, intuitive, thinking and judging sides of those scores, out of 40. That is why the list skews academic and orderly rather than glamorous. Your personal quiz result can still differ, because your answers weight the four dimensions by strength, not just by letter — a strongly intuitive INTJ and a mildly introverted one should not necessarily land in the same place. Treat this page as the type-level shortlist, then let the quiz argue with it."],
 needs=[
  ("Deep-focus infrastructure","INTJs need third places that protect concentration: serious libraries, quiet cafés that tolerate a laptop for three hours, and neighborhoods where a walk clears the head instead of dodging crowds. A city that only offers nightlife and networking will feel like a subscription you never use."),
  ("Competence density","You recharge around people who are good at something hard. University towns, research corridors and engineering hubs give INTJs the rare pleasure of conversations that go somewhere — and employers who evaluate output instead of enthusiasm."),
  ("Autonomy in daily logistics","Predictable transit, orderly streets and services that work without small talk. Every unit of friction a city removes from errands is a unit of energy returned to the plan."),
  ("An exit ramp to nature or quiet","Even the most urban INTJ needs a pressure valve: trails, water, or a neighborhood edge where the skyline stops. The best INTJ cities pair a serious core with an easy escape.")],
 day="Picture a Tuesday in the right INTJ city. You wake without an alarm negotiating with traffic noise, work a focused block while the city does its own thing, and take lunch somewhere that does not require a performance. In the afternoon there is a seminar, a lab, a bookstore or a colleague who actually read the paper. Evening is a walk, a planned dinner with one of the three people you genuinely like, and an early night that nobody finds strange. Nothing about the day is spectacular — and that is exactly the point. INTJs do not need a city to entertain them. They need a city that gets out of the way of a well-built life, then occasionally hands them a problem worthy of their brain. If your current city makes every ordinary day feel like wading, that friction, repeated for years, is the real cost of staying.",
 mistakes=[
  "Choosing the prestige city over the fit city: a famous skyline does not compensate for rent that forces you into client-facing work you hate.",
  "Underestimating social maintenance costs: in a hyper-extroverted city, declining invitations becomes a weekly negotiation that drains the same battery as the events would.",
  "Ignoring climate as a focus variable: months of grey or brutal heat quietly change how much deep work a year actually contains."],
 faq=[
  ("What is the best city for an INTJ in the USA?","On our 50-city index, Palo Alto scores highest for INTJs (34/40), followed by Boston (33/40), because both combine introvert-friendly daily life with extreme competence density. The right pick still depends on budget: Palo Alto and Boston are both expensive, which is why Seattle, Washington D.C. and Raleigh round out the top five as more livable compromises."),
  ("Do INTJs prefer big cities or small towns?","Most INTJs prefer a city large enough for anonymity and specialized work, with neighborhoods quiet enough to think in. Pure small towns can feel socially exposed — everyone knows your business — while the biggest metros tax attention. Mid-to-large academic and tech cities are the usual sweet spot."),
  ("Are INTJs happy in New York City?","Some are, especially in research, finance or engineering roles with real autonomy. But New York scores as a strongly extroverted, fast city in our index, so INTJs there typically need a quiet neighborhood, a short commute and strict calendar control to make it sustainable."),
  ("How is this ranking different from the quiz result?","This page ranks cities for the INTJ type as a whole. The quiz ranks them for you, weighting how strongly you lean on each dimension and what you said about pace, budget and lifestyle. Your #3 city is free to see; the report unlocks #1 and #2.")],
 city_notes={
  "palo-alto":("Palo Alto is the purest INTJ environment on the list: a town built by and for people who would rather build the future than talk about it. Stanford, research labs and serious builders mean competence density is off the charts, and the social contract is refreshingly low-performance — nobody is impressed by your weekend, only by your work.","The cost is the catch, and it is not a small one. Housing prices can force exactly the compromises INTJs hate: roommates, long commutes, or staying in a job for the salary. Run the numbers before you fall in love."),
  "boston":("Boston pairs an introvert-tolerable street life with the densest academic ecosystem in the country. INTJs get libraries, lectures, research hospitals and employers who respect credentials and output, plus neighborhoods where being quietly serious reads as normal. The city rewards long-term plans, which is your native language.","Winters are real and the social scene can feel cliquish through school and work networks. Budget for the cold — literal and social — and build your circle deliberately through interest-based groups."),
  "seattle":("Seattle understands the INTJ operating system: coffee, rain, headphones, and a tech culture where deep work is a status symbol. The grey season that depresses other types often reads to INTJs as permission to stay in and build. Add water, mountains and bookish neighborhoods, and the pressure valves are built in.","The famous Seattle freeze is real — making friends takes structured effort. If you move for work, join one recurring technical or hobby group in the first month, before the routine hardens."),
  "washington-dc":("Washington D.C. is the most judging-friendly city on this list: orderly, credential-driven and organized around institutions with long time horizons. INTJs who work in policy, research, law or strategy find that the city literally runs on the memos and systems they are good at, and the museum-and-library infrastructure is free and excellent.","It is a company town, and the company is government. If your work sits outside that orbit, the networking culture can feel like a tax. Choose a neighborhood for quiet, not for proximity to receptions."),
  "raleigh":("Raleigh is the value pick: Research Triangle employers, a university ecosystem and forest-filled suburbs at a cost of living that does not require a Palo Alto salary. For INTJs who want the competence density without the coastal rent, it is the rational choice — which is, of course, the most INTJ sentence on this page.","You will likely need a car, and the urban core is smaller than coastal peers. If walkable anonymity matters more than space and savings, weight Seattle or Boston higher.")}),
"INFP": dict(
 intro=[
  "INFPs do not relocate for a skyline. They relocate for a feeling: the sense that a place will let their inner life breathe instead of constantly asking it to justify itself. The best cities for INFPs share a recognizable recipe — an arts scene that is lived-in rather than performed, nature close enough to reach on a bad day, housing that does not force a soul-crushing job, and a social culture where sensitivity reads as depth rather than fragility. When an INFP finds that combination, something unlocks. The poems, projects and plans that stayed hypothetical in the wrong city start becoming real, because the environment is finally feeding the imagination instead of billing it.",
  "The ranking below uses the same 50-city index behind our quiz: each city is scored 0–10 on E, N, T and J, and an INFP fit score adds the introverted, intuitive, feeling and perceiving sides, out of 40. That is why gentle, artsy, slightly scruffy cities rise to the top and polished corporate hubs sink. Your personal result may differ — a strongly intuitive INFP with a love of structure could land somewhere more orderly — which is exactly what the free quiz is for. Use this list as the type-level shortlist, then check which of these places your own answers actually point to."],
 needs=[
  ("Creative oxygen","INFPs need bookstores, small venues, studios, markets and people making things for love rather than scale. A city where art is a lifestyle, not a luxury brand, keeps your own work alive."),
  ("Gentle social texture","Low-pressure friendliness: cafés where lingering is normal, groups organized around shared values, and no penalty for disappearing into your head for a week. INFPs bond slowly and deeply; the city should allow that pace."),
  ("Nature within reach","Trails, rivers, desert or coast — some landscape that mirrors your inner weather and gives big feelings somewhere to go. For many INFPs this is not a bonus. It is the therapy budget."),
  ("Rent that protects the dream","If housing forces 60-hour weeks in work that violates your values, the city is wrong no matter how pretty it is. Affordable-enough is a creative requirement, not a compromise.")],
 day="A good INFP day in the right city is unremarkable from the outside and quietly perfect from the inside. Morning light through a window you actually like. A walk where the neighborhood itself — murals, gardens, odd little shops — gives your mind material instead of noise. Work that either means something or at least leaves enough of you intact for the real work: the writing, the music, the illustration, the project with no deadline but your own. In the evening, one or two people who get it, or blessed solitude with a book and rain on the roof. INFPs often blame themselves for not thriving in cities that were simply built for other nervous systems. The right city does not fix your life. It stops arguing with it, and that silence is where your best work has been waiting.",
 mistakes=[
  "Moving for a partner or a job into a city whose values grate daily, then calling the resulting numbness a personal failure.",
  "Choosing the famous arts capital whose rent quietly deletes the time and energy art requires.",
  "Isolating completely: INFPs need low-pressure community on tap, or the inner world curdles into rumination. Pick the neighborhood, not just the city."],
 faq=[
  ("What is the best city for an INFP in the USA?","Portland tops our index for INFPs (30/40), with Burlington, Santa Fe and Asheville close behind. All four combine introvert-friendly social texture, a real arts scene and nature at the edge of town. Portland is the biggest and most anonymous; Burlington and Asheville are smaller and more community-woven."),
  ("Do INFPs like living in big cities?","INFPs often like big-city anonymity and culture but dislike big-city cost and pace. The pattern that works is a mid-sized creative city, or a quiet, artsy neighborhood inside a larger metro where daily life stays gentle."),
  ("What cities should INFPs avoid?","Cities whose culture is dominated by status competition, aggressive sales energy or relentless extroversion tend to drain INFPs fastest — especially when high rent forces values-misaligned work. It is less about the name on the map and more about that combination."),
  ("How is this different from my quiz result?","This page ranks cities for INFPs in general. The quiz weights your personal answers — how introverted, how intuitive, what budget and climate you chose — so your #3 free city may be a place that fits you even better than the type average.")],
 city_notes={
  "portland":("Portland is the INFP archetype for a reason: indie bookstores, niche hobbies taken seriously, a rainy season that legitimizes staying in with a project, and a culture where being a sensitive weirdo is basically the dress code. In our index it is one of the most introverted and intuitive cities in the country, and it shows in daily life.","The grey months are long, and the city's problems are visible. Visit in February, not just in rose season, and pick a neighborhood where you can afford to stay long enough to root."),
  "burlington":("Burlington is the small-city version of the INFP dream: a lake, mountains, a university, progressive values and a scale where your creative work can actually become known. It scores at the intuitive ceiling of our index, and the pace lets feelings finish their sentences.","Winters are serious and the job market is small. Remote income or a university-adjacent role makes Burlington sing; without one, research employment before you romanticize it."),
  "santa-fe":("Santa Fe offers INFPs high-desert light, an arts economy that has run for generations, and a spiritual-but-not-pushy atmosphere where inner life is taken seriously. Adobe walls, starry nights and slow mornings: it is a city that looks the way INFPs feel on their best days.","It is a car city with a tourist layer and a real cost of living. The magic is in the residential edges and studio community, so explore beyond the plaza before deciding."),
  "asheville":("Asheville wraps INFPs in Blue Ridge green: craft everything, drum circles, mountain trails ten minutes from a café where nobody rushes you. It is soulful without being sleepy, and the creative community is dense enough that an INFP can find their people without performing extroversion.","Tourism inflates prices and crowds the center in season. Locals build life in the neighborhoods and the trails — plan to do the same, and check wages against rent honestly."),
  "new-orleans":("New Orleans is the extroverted cousin on this list, and INFPs who love it, love it fiercely: music in the street, history in the walls, a laissez-faire attitude toward eccentricity and grief alike. For an INFP whose inner world is vivid and sensory, the city matches the volume.","Heat, storms and infrastructure strain are real. It suits INFPs who recharge through beauty and community more than through quiet — know which kind you are before you sign a lease.")}),
"ENFP": dict(
 intro=[
  "ENFPs move toward energy the way plants move toward light — instinctively, and then all at once. The best cities for ENFPs are not simply the biggest party towns; they are places where new people, new ideas and new versions of yourself keep appearing without you having to manufacture them. An ENFP in the right city feels like the world is collaborating: a stranger becomes a collaborator, a Tuesday becomes a story, a hobby becomes a business. In the wrong city — too quiet, too rigid, too socially closed — the same person starts to feel like a sparkler in a drawer, and usually blames themselves before they blame the map.",
  "Our ranking comes from the 50-city index behind the MBTI City quiz, where every city carries E/N/T/J scores and an ENFP fit score adds the extroverted, intuitive, feeling and perceiving sides, out of 40. That formula rewards warm, creative, spontaneous cities over merely loud ones, which is why soulful New Orleans outranks pure nightlife capitals. Your personal quiz result can reorder the list — an ENFP who leans practical may land in a more structured city — so treat this as the type-level shortlist and let your answers have the final word."],
 needs=[
  ("People who say yes","ENFPs need a social culture with low barriers: strangers who talk, groups that welcome newcomers, plans that form in an afternoon. A city where friendship requires a six-month application process will starve you no matter how pretty it is."),
  ("Creative collisions","Music, film, startups, festivals, weird little scenes — ENFPs generate ideas by bumping into other people's. Density of interesting humans is your real infrastructure."),
  ("Freedom with a floor","Spontaneity needs affordable-enough rent and flexible work options, or every adventure becomes a financial anxiety. The best ENFP cities let you improvise without free-falling."),
  ("Sunshine or its social equivalent","Many ENFPs run on light and outdoor life. If the climate is grey, the indoor social scene has to be exceptional to compensate.")],
 day="An ENFP day in the right city has a plot. Coffee turns into a conversation, the conversation into an invitation, the invitation into the thing you will still be telling people about next year. Work happens in bursts between humans, and somehow the humans are the work — the collaborator, the audience, the first customer. Evenings rarely end where they were planned, and that is not a bug in your life; it is the feature the whole personality runs on. The risk is not boredom, it is diffusion: twelve open loops and no finished project. The best ENFP cities quietly help here, with communities that celebrate starting and also notice who actually ships. If your current city makes you feel like you have to shrink your enthusiasm to be taken seriously, that is data. Somewhere on this list, your natural volume is the local volume.",
 mistakes=[
  "Choosing the quiet, sensible city for a partner or a spreadsheet, then slowly going flat and calling it maturity.",
  "Confusing nightlife with community: ENFPs need recurring people and projects, not just crowds. Check for scenes, not just bars.",
  "Ignoring the follow-through environment: a city with zero structure can turn your gift for starting into a trail of almosts."],
 faq=[
  ("What is the best city for an ENFP in the USA?","New Orleans tops our index for ENFPs (32/40) — the highest type score on this site — because it combines extroverted warmth, intuitive soulfulness and perceiving spontaneity like nowhere else. Los Angeles, Austin, Miami and Savannah follow, each with a different flavor of creative energy."),
  ("Do ENFPs need to live in a big city?","ENFPs need people-density more than city size. A mid-sized city with a strong creative scene and welcoming culture can beat a giant metro where social life is locked inside existing circles. Savannah on this list is the proof."),
  ("What cities drain ENFPs most?","Quiet, rigid, socially closed places where spontaneity is treated as immaturity. ENFPs can adapt for a season, but long-term the enthusiasm that powers their work and relationships starts to dim."),
  ("How is this ranking different from the quiz?","This page ranks for ENFPs as a type. The quiz weights your own answers — budget, climate, how strongly extroverted you are — so your free #3 city might be a place this list ranks lower but that fits your actual life better.")],
 city_notes={
  "new-orleans":("New Orleans is the ENFP capital of our index, and it earns it: music spilling out of doorways, strangers who talk like old friends, a culture that treats joy and grief as public, shared things. For an ENFP, the city supplies endless beginnings — bands, projects, people — with a soulfulness that keeps the fun from feeling shallow.","The heat, storms and infrastructure are not footnotes. ENFPs who need reliable systems to finish things should build their structure deliberately, because the city will happily improvise with you forever."),
  "los-angeles":("Los Angeles gives ENFPs scale: every scene exists here, every reinvention is normal, and sunshine keeps the social calendar outdoors year-round. If your ideas need an audience, collaborators or a camera, LA is the largest pond of possibility in the country, and ENFP charisma is legal tender.","The sprawl taxes exactly what ENFPs love — spontaneous proximity. Choose a neighborhood as your village and treat the rest of the city as a day trip, or the driving will eat the magic."),
  "austin":("Austin blends ENFP ingredients at a livable scale: live music as a civic religion, a startup-and-creative economy that rewards pitching ideas, and a keep-it-weird social contract that welcomes newcomers fast. It is extroverted and intuitive without requiring New York armor.","Growth has raised rents and traffic. The ENFP move is to live near your scene — music, tech or outdoors — rather than chasing the cheapest lease across town."),
  "miami":("Miami is ENFP energy in neon: international, warm, spontaneous and unapologetically expressive. For ENFPs whose creativity is social and sensory — events, content, hospitality, performance — the city offers a year-round stage and a culture that celebrates exactly your volume.","Costs and climate extremes are real, and the scene can skew transactional. Anchor yourself in one genuine community, not just the party circuit, so the energy compounds instead of evaporating."),
  "savannah":("Savannah is the gentle ENFP option: moss-draped squares, an arts college infusing young creative energy, and a social pace where charm opens doors. ENFPs who want warmth and story-rich streets without big-city intensity often find their nervous system and their social life both fed here.","It is smaller and hotter than it looks in photos, and career options are narrower. Remote work or a creative trade turns Savannah from a lovely visit into a sustainable home.")}),
"INTP": dict(
 intro=[
  "INTPs are looking for a city that leaves them alone in interesting company. The best cities for INTPs combine cheap-enough rent to protect unstructured thinking time, a dense supply of curious people and odd institutions, and a social culture with no penalty for disappearing into a rabbit hole for three weeks. INTPs rarely need a city to impress them. They need it to not interrupt — and then, occasionally, to hand them a makerspace, a lecture, a weird bookstore or a friend who wants to argue about consciousness at 1 a.m.",
  "This ranking uses the same 50-city index as our quiz: cities carry E/N/T/J scores from 0 to 10, and an INTP fit score adds the introverted, intuitive, thinking and perceiving sides, out of 40. Expect quirky, intellectual, slightly underpriced places rather than polished corporate hubs. Your personal quiz result may differ, because it weights how strongly you lean on each dimension — an INTP with a strong judging streak may land somewhere more orderly. Start with this shortlist, then let your answers argue."],
 needs=[
  ("Cheap time","Rent is an intellectual variable. Every hundred dollars a month you do not have to earn in structured work is hours returned to the project that actually matters to you."),
  ("Curiosity infrastructure","Universities, hackerspaces, libraries, niche meetups, used bookstores. INTPs do not need many people; they need the right five, findable on demand."),
  ("Low social tax","A culture where declining, vanishing and reappearing needs no apology. INTP friendship is low-maintenance by design; the city should match."),
  ("Tolerance for weird","Your hobbies, career path and schedule will not look standard. Cities that find that normal save you a lifetime of explaining.")],
 day="A good INTP day has long, unbroken stretches and a few high-quality interruptions. You wake when the brain wakes, work on the thing — code, theory, instrument, system — while the city minds its business, then surface for food and maybe one excellent conversation. Nobody schedules your fun. Nobody asks why you have not been seen in a fortnight. In the evening there is a talk, a build night, a game, or simply the next layer of the rabbit hole. INTPs often underestimate how much environment shapes output: the same person who produces nothing in a high-rent, high-maintenance city becomes quietly prolific where time is cheap and curiosity is stocked. You are not lazy. You are a research program that needs the right lab conditions.",
 mistakes=[
  "Paying prestige-city rent that forces structured, people-heavy work and leaves no unstructured time — the one resource your best thinking needs.",
  "Choosing total isolation: INTPs still need a few minds to spar with, or ideas stop getting tested.",
  "Ignoring climate and walkability: thinking walks are part of the process, and a car-dependent sprawl quietly removes them."],
 faq=[
  ("What is the best city for an INTP in the USA?","San Francisco, Burlington and Tucson tie at the top of our index for INTPs (27/40) — three very different answers. San Francisco offers maximum curiosity density at maximum rent; Burlington offers a small intellectual town by a lake; Tucson offers desert calm and low costs. Budget usually decides."),
  ("Do INTPs prefer cities or small towns?","INTPs often thrive in college towns and quirky mid-sized cities: enough anonymity and institutions, without big-city rent and social tax. Pure rural isolation can starve the idea supply."),
  ("What drains INTPs in a city?","High rent forcing rigid work, constant social obligation, and cultures that treat curiosity as impractical. INTPs leave those cities quietly, usually after years of blaming themselves."),
  ("How does the quiz result differ from this list?","This page ranks for the type. The quiz weights your answers — budget, climate, strength of each preference — so your free #3 city may be a better personal fit than the type-level top five.")],
 city_notes={
  "san-francisco":("San Francisco is the INTP density play: the highest concentration of people building strange new things, lectures and meetups for every obsession, and a culture where a hoodie and a theory outrank a suit. In our index it is maximally intuitive and strongly thinking — your two home dimensions.","Rent is the tax on all of it, and it can force exactly the structured work that eats thinking time. It works best with remote or high-leverage income already secured."),
  "burlington":("Burlington gives INTPs a university, a lake, progressive weirdness and a scale where you can know the interesting people without performing for a metropolis. It scores at the intuitive ceiling of our index and keeps social tax near zero.","Winters and a small job market are the trade. Remote income turns Burlington into a thinking retreat with a town attached."),
  "tucson":("Tucson is the underrated INTP pick: desert light, astronomers, a university, low costs and a laid-back culture that never asks why you are still thinking about that. Cheap time plus clear skies is a powerful combination for a mind like yours.","Heat is serious and you will likely drive. If your thinking happens on walks, plan them for mornings and mountains."),
  "seattle":("Seattle pairs INTP-friendly introversion with serious technical employment: coffee, rain, bookstores and employers who pay for deep systems thinking. The grey season functions as a focus feature for many INTPs.","Costs have climbed and friend-making takes structure. Join one recurring technical group early; INTPs bond over shared problems, not parties."),
  "portland":("Portland stocks the INTP habitat: indie bookstores, niche hobby scenes, makerspaces and a culture where an unconventional life needs no defense. It is among the most introverted and intuitive cities in our index.","The grey months and visible urban problems are real. Visit in winter, and check that your income plan survives contact with local wages.")}),
"ENTJ": dict(
 intro=[
  "ENTJs do not move to a city; they acquire a base of operations. The best cities for ENTJs are places where ambition is the local language, decisions move at your speed, and there is a ladder worth climbing — or better, a market where you can build your own. ENTJs wilt in cities where everything requires consensus, where success is politely resented, or where the ceiling is visible from the lobby. Give an ENTJ a dense network of capable people, real stakes and room to reorganize something broken, and the city becomes fuel.",
  "This ranking comes from the 50-city index behind our quiz, where each city carries E/N/T/J scores and an ENTJ fit score adds the extroverted, intuitive, thinking and judging sides, out of 40. Power centers rise to the top, as they should. Your personal quiz result can still reorder things — an ENTJ who values climate or cost may land in Dallas or Charlotte instead — because the quiz weights your answers, not just your letters. Use this list to see where your type concentrates, then check where you personally rank."],
 needs=[
  ("Decision velocity","ENTJs need a city where deals, hires and plans move in days, not quarters. Slow, permission-heavy cultures read to you as broken systems — because to you, they are."),
  ("Capable peers and rivals","You are sharpened by people who can keep up. Finance, law, tech and media hubs supply both the team you want to lead and the competition that keeps you honest."),
  ("Visible ladders","Clear hierarchies, titles that mean something and markets where results convert into status and equity. ENTJs do not fear hierarchy; they fear a flat ceiling."),
  ("Infrastructure that respects time","Direct flights, functioning transit or easy driving, services that answer. Every hour a city wastes is an hour you will resent it for.")],
 day="An ENTJ day in the right city starts before the city does and still feels too short. Morning: numbers, decisions, a team that executes without being chased. Midday: a negotiation where being direct is respected rather than managed. Afternoon: a room where your plan wins because it is the best plan, not because you softened it for feelings. Evening: dinner with people building things, where the conversation is a mastermind session nobody had to organize. ENTJs often misdiagnose a bad city fit as a motivation problem. It rarely is. Put the same drive in a market with velocity and capable peers, and the energy that felt like frustration becomes momentum. The question is never whether you will work hard. It is whether the city will compound the work or tax it.",
 mistakes=[
  "Choosing the relaxed lifestyle city for balance, then spending five years trying to speed it up single-handedly.",
  "Underestimating network geography: in power-center industries, being physically present still closes rooms that video calls cannot.",
  "Buying status housing before the business case: ENTJs respect leverage, and a mortgage that removes your risk capacity is bad strategy."],
 faq=[
  ("What is the best city for an ENTJ in the USA?","New York City, Washington D.C. and Palo Alto tie at the top of our index for ENTJs (34/40). New York offers maximum market scale, Washington offers institutional power, and Palo Alto offers the builder economy. Boston and Ann Arbor follow for ENTJs who want intellectual density with slightly less chaos."),
  ("Do ENTJs like living in big cities?","Generally yes — ENTJs feed on density of opportunity, capable people and decision velocity, all of which scale with city size. The exception is the ENTJ building something remote-first, who may prefer a lower-cost base with an airport."),
  ("What cities frustrate ENTJs most?","Slow, consensus-bound, anti-ambition cultures where directness is treated as rudeness and nothing ships. ENTJs can visit those places happily; living there turns their core strength into a daily conflict."),
  ("How is this different from my quiz result?","This page ranks cities for ENTJs as a type. The quiz weights your answers on budget, climate and pace, so your free #3 city may be a more practical base than the type-level top five.")],
 city_notes={
  "nyc":("New York is the ENTJ arena: the largest concentration of money, media, law and ambition in the country, in a city that respects directness and results. If your plan needs scale — capital, customers, talent, press — nowhere else compounds it faster.","Cost and competition are the entry fee. New York rewards ENTJs with a clear edge and punishes vague ambition at full price. Arrive with a wedge, not a wish."),
  "washington-dc":("Washington D.C. is power with an org chart. For ENTJs in policy, law, defense, consulting or strategy, it is the one city where your love of structure and long games is the native operating system, and where relationships compound for decades.","It is a one-industry town at heart. If your ambitions sit outside government and its orbit, the networking culture becomes overhead instead of leverage."),
  "palo-alto":("Palo Alto is where ENTJ builders go to turn companies into categories. The density of founders, funders and technical talent means your execution speed gets matched instead of managed, and ambition needs no apology.","Housing costs and a quieter social scene are the trade. Many ENTJs live in San Francisco and treat Palo Alto as the office — decide which half you need daily."),
  "boston":("Boston gives ENTJs an intellectual power base: universities, biotech, finance and hospitals, in a compact, orderly city that respects credentials. It suits the ENTJ who wants to lead serious institutions rather than chase hype cycles.","Winters and a reserved social culture require patience. Your directness lands better once people know your track record — sequence accordingly."),
  "ann-arbor":("Ann Arbor is the sleeper ENTJ pick: a top university, research money and a highly educated population in a manageable, lower-cost package. For ENTJs building in education, health or tech who want talent without coastal burn rate, the math is excellent.","It is still a college town in scale. If your market needs a major metro's rooms and runways, treat Ann Arbor as a base with Detroit and Chicago in reach.")}),
"ENTP": dict(
 intro=[
  "ENTPs need a city that can keep up with the conversation. The best cities for ENTPs are idea markets: places dense with founders, artists, debaters and beautiful weirdos, where a pitch at a bar can become a company and nobody asks you to pick one identity and stick to it. ENTPs suffocate in cities where the social script is fixed, the career ladder has one rail, and curiosity is treated as a phase. Give an ENTP novelty, audience and low cost of experimentation, and they will generate more beginnings than most cities know what to do with — which is exactly the point.",
  "Our ranking uses the 50-city index behind the quiz: cities carry E/N/T/J scores, and an ENTP fit score adds the extroverted, intuitive, thinking and perceiving sides, out of 40. Creative, argumentative, slightly chaotic cities rise. Your personal result may differ — the quiz weights your answers on budget, climate and pace — so treat this as the type-level shortlist and let your own answers reorder it."],
 needs=[
  ("Idea density","Founders, creators, researchers and professional arguers within walking distance. ENTPs think by talking; the city must supply worthy sparring partners daily."),
  ("Cheap experiments","Low-enough rent and flexible work so a failed startup, show or pivot is a story, not a catastrophe. ENTPs need many shots on goal."),
  ("Audience and stages","Meetups, comedy, demo days, festivals, media. Your ideas sharpen in public; a city with no stages wastes your best feedback loop."),
  ("Permission to pivot","A culture where changing direction reads as range, not flakiness. ENTPs reinvent; the city should applaud rather than audit.")],
 day="An ENTP day in the right city is a pinball machine with good lighting. A morning idea gets stress-tested over coffee by someone smarter than you in one specific way. By lunch it has mutated twice. Afternoon is a build sprint, a pitch, a rehearsal or a negotiation you are enjoying slightly too much. Evening offers three overlapping events and you will attend two and a half. The danger is never boredom — it is the trail of almost-finished brilliance. The best ENTP cities quietly solve this with communities that celebrate launches and partners who love the last ten percent. If your current city makes you feel like your curiosity is a discipline problem, consider that the environment, not the mind, may be undersized.",
 mistakes=[
  "Moving somewhere sensible and quiet for focus, then manufacturing chaos to feel alive.",
  "Paying so much rent that experimentation stops: ENTPs need a low burn rate more than a prestigious address.",
  "Choosing scenes over substance — a city full of talkers and no builders will mirror your weakness back at you."],
 faq=[
  ("What is the best city for an ENTP in the USA?","San Francisco tops our index for ENTPs (31/40), followed by Austin, New York City, New Orleans and Las Vegas. San Francisco offers the densest idea market; Austin offers it at a friendlier scale and cost; New Orleans and Las Vegas add spontaneity and stage energy."),
  ("Do ENTPs get bored in small cities?","Usually, unless the small city has a university or a strong creative scene. ENTPs need a renewable supply of new people and problems; without it, they start arguing with the furniture."),
  ("What cities drain ENTPs?","Rigid, routine-bound places where questioning the process is treated as insubordination. ENTPs can comply for a while, then either leave or become the office problem."),
  ("How does the quiz differ from this ranking?","This page ranks for ENTPs in general. The quiz weights your answers — budget, climate, pace — so your free #3 city may fit your actual life better than the type average.")],
 city_notes={
  "san-francisco":("San Francisco is the ENTP idea market at full density: founders, researchers and professional contrarians in a city that has reinvented itself repeatedly and expects you to do the same. Debate is a contact sport here, and pivoting is a résumé line.","Rent can kill the experimentation budget that makes ENTP life work. It suits ENTPs with income secured or a genuinely fundable idea."),
  "austin":("Austin gives ENTPs the festival-circuit version of the idea life: live music, startups, comedy and a social culture that says yes quickly. It is extroverted and intuitive at a scale where you can actually know the scene instead of drowning in it.","Growth has raised costs and traffic. Live near your scene; an ENTP stuck commuting loses the collisions the city is for."),
  "nyc":("New York offers ENTPs infinite stages: media, finance, comedy, startups and the best argument partners on earth, available at 1 a.m. If your ideas need an audience and a market simultaneously, the density is unmatched.","The cost of experimentation is the highest in the country. New York ENTPs need revenue discipline or a patron — ideally both."),
  "new-orleans":("New Orleans is the soulful ENTP pick: spontaneous, musical, eccentric and allergic to taking itself too seriously. Ideas here become parades, bands and businesses with a speed that delights the ENTP nervous system.","Infrastructure and storms demand a resilience budget. Build your systems before the city tests them."),
  "las-vegas":("Las Vegas runs on ENTP fuel: risk, showmanship, negotiation and reinvention, with a 24-hour stage and no judgment for a wild pivot. For ENTPs in entertainment, hospitality, sales or startups, the energy is honest about what it is.","The city will happily amplify your worst impulses too. ENTPs who thrive here install guardrails — money, sleep, one finisher partner — before they need them.")}),
"INFJ": dict(
 intro=[
  "INFJs are looking for a city with a soul they can hear. The best cities for INFJs combine quiet beauty, depth of culture and a community where meaning is a normal topic of conversation — not a dinner-party risk. INFJs absorb the emotional weather of a place more than most types, so a harsh, cynical or purely transactional city does not just annoy them; it depletes the exact inner resources their insight runs on. In the right city, an INFJ's life gets simpler and deeper at once: fewer, truer people; work that matters; landscape that restores.",
  "This ranking comes from the 50-city index behind our quiz, where cities carry E/N/T/J scores and an INFJ fit score adds the introverted, intuitive, feeling and judging sides, out of 40. Soulful, artistic, nature-adjacent cities rise to the top. Your personal quiz result can differ — it weights your answers on climate, budget and pace — so use this as the type-level shortlist, then see which city your own answers point to."],
 needs=[
  ("Emotional weather you can live in","INFJs feel a city's mood in their body. Kind, unhurried, beauty-valuing places restore you; aggressive status arenas quietly drain the battery insight runs on."),
  ("Depth on tap","Bookstores, contemplative communities, arts, lectures, spiritual-but-grounded scenes. INFJs need conversations that go below the surface without an appointment."),
  ("Nature as regulation","Mountains, desert, lake or forest within easy reach. For INFJs, landscape is not scenery; it is how the nervous system resets after absorbing everyone else."),
  ("A small, true circle","Cities where community forms around values and interests, so your few-deep-friendships style is an asset instead of a social deficit.")],
 day="An INFJ day in the right city feels like exhaling. Morning quiet that is actually quiet. Work — counseling, writing, research, building something humane — that uses your insight instead of asking you to mute it. A walk where the landscape does half your processing for you. One deep conversation instead of ten shallow ones, and an evening that ends with enough of you left for your own inner life. INFJs often spend years in cities that require constant shielding, then wonder why their clarity went missing. Clarity is environmental. When the place stops shouting, the INFJ signal — the quiet knowing about people and futures — comes back at full strength, and work, love and health tend to follow it.",
 mistakes=[
  "Choosing the impressive city whose emotional weather you have to recover from every weekend.",
  "Moving somewhere beautiful but socially empty: INFJs need a values-based community, not just a view.",
  "Ignoring cost pressure: rent that forces misaligned work will corrode an INFJ faster than almost any other type."],
 faq=[
  ("What is the best city for an INFJ in the USA?","Santa Fe tops our index for INFJs (28/40), followed by Burlington, Portland, Asheville and Seattle. All five pair introvert-friendly daily life with arts, depth and nearby nature. Santa Fe is the most contemplative; Seattle is the big-city option with real employment depth."),
  ("Do INFJs like big cities?","INFJs can thrive in big cities with the right neighborhood — quiet, bookish, nature-adjacent — and work that means something. What drains them is not size but harshness: cynicism, noise and purely transactional culture."),
  ("What cities should INFJs avoid?","Places dominated by status competition and aggressive self-promotion tend to exhaust INFJs, especially at high rent. The combination of emotional harshness and financial pressure is the one to avoid."),
  ("How is this different from my quiz result?","This page ranks for INFJs as a type. The quiz weights your personal answers, so your free #3 city may fit your climate, budget and pace better than the type-level top five.")],
 city_notes={
  "santa-fe":("Santa Fe is the INFJ archetype in our index: high-desert light, an arts and contemplative culture generations deep, and a pace that lets insight arrive. It scores at the intuitive ceiling, and daily life there treats inner work as normal adult activity.","It is a car city with tourist layers and real housing costs. The INFJ life happens in the residential edges and studio community — explore those, not just the plaza."),
  "burlington":("Burlington offers INFJs a lake, mountains, a university and progressive, community-woven small-city life. It is intuitive, gentle and values-forward, at a scale where your contributions become visible and your circle can be small and true.","Winters are long and jobs are fewer. Remote or university-adjacent income makes Burlington sustainable; check that first."),
  "portland":("Portland gives INFJs bookish introversion with a real city attached: indie culture, rainy reading weather, niche communities for every depth interest, and nature in every direction. It is one of the most introverted, intuitive cities in our index.","Grey months affect mood more than INFJs expect. Build light, movement and community rituals before winter, not during it."),
  "asheville":("Asheville wraps INFJs in Blue Ridge green and a craft-and-healing culture that speaks their language. Mountain trails, soulful small venues and a community that values inner life make it easy to build the few-deep-connections life INFJs actually want.","Tourism inflates the center and wages lag rents. Live like a local — neighborhoods, trails, off-season rhythms — and run the budget honestly."),
  "seattle":("Seattle is the INFJ big-city compromise: introverted tech culture, coffee-and-rain contemplation weather, serious employers and water and mountains for regulation. For INFJs who need career depth without extrovert performance, it is the strongest large option.","The social freeze is real, and costs are high. Join one values-based group in month one; INFJs bond through shared meaning, not small talk.")}),
"ENFJ": dict(
 intro=[
  "ENFJs move toward people they can lift — and places that let them. The best cities for ENFJs are warm, connected and community-dense: cities with strong schools, nonprofits, teams and neighborhoods where organizing humans around a shared good is a recognized way of life. An ENFJ in a cold, anonymous, purely transactional city does not just get lonely; their core gift goes unused, and unused gifts curdle into restlessness. In the right city, an ENFJ becomes infrastructure: the mentor, the connector, the person whose calendar holds a community together.",
  "Our ranking uses the 50-city index behind the quiz, where each city carries E/N/T/J scores and an ENFJ fit score adds the extroverted, intuitive, feeling and judging sides, out of 40. Warm, people-forward cities with structure rise. Your personal quiz result may differ — it weights your answers on budget, climate and pace — so treat this as the type-level shortlist and let your answers have the final say."],
 needs=[
  ("Community density","Neighborhoods, schools, faith or civic groups, teams — ENFJs need ready-made human ecosystems to join and improve, not a blank social map."),
  ("Appreciative culture","You give generously; the city should notice. Warm, expressive, gratitude-normal cultures refill the tank that cold, ironic ones drain."),
  ("People-centered work","Education, health, coaching, HR, community leadership, media with a mission. ENFJs need roles where developing humans is the job, not a side quest."),
  ("Structure with heart","Enough order to plan gatherings and programs that actually happen, without bureaucracy that smothers initiative.")],
 day="An ENFJ day in the right city is full in the good way. Morning with people who are glad to see you. Work that visibly helps someone grow — a class, a team, a client, a community program with your fingerprints on it. Afternoon coffee that becomes mentoring, because it always does. Evening: a table you gathered, people laughing, somebody's life slightly reorganized by a connection you made. ENFJs rarely need a city to entertain them; they need a city that receives what they give and gives back. The warning sign of a wrong city is giving into a void — organizing, caring and hosting for people and institutions that never reciprocate. In the right place, reciprocity is the culture, and your energy compounds instead of leaking.",
 mistakes=[
  "Choosing the prestigious, cold city and trying to warm it single-handedly for a decade.",
  "Moving where your people-work is underpaid and unappreciated, then burning out while smiling.",
  "Forgetting your own needs in the move math: ENFJs plan for everyone's growth except their own. Budget for your restoration too."],
 faq=[
  ("What is the best city for an ENFJ in the USA?","New York City tops our index for ENFJs (28/40) on sheer people-density and mission-driven institutions, followed by Los Angeles, Nashville, Washington D.C. and New Orleans. Nashville is the warmest community pick; Washington suits ENFJs in public service and advocacy."),
  ("Do ENFJs need a big city?","ENFJs need people-density and community institutions, which big cities supply — but a warm mid-sized city with strong schools and civic life can beat a giant anonymous metro. Nashville and Charlotte-style cities often fit beautifully."),
  ("What drains ENFJs in a city?","Coldness and non-reciprocity: places where caring is treated as naivety and community is weak. ENFJs will over-give there until they burn out."),
  ("How does the quiz differ from this list?","This page ranks for ENFJs as a type. The quiz weights your answers on budget, climate and pace, so your free #3 city may be a warmer personal fit than the type average.")],
 city_notes={
  "nyc":("New York gives ENFJs the largest possible field for their gift: schools, nonprofits, media, teams and neighborhoods full of people to connect and develop. If your mission needs scale and diversity, no city offers more humans per square mile who might need exactly you.","Cost and pace can turn giving into grinding. ENFJs in New York need a neighborhood village and boundaries, or the city will spend their whole heart."),
  "los-angeles":("Los Angeles suits ENFJs whose mentoring runs through creativity: coaching, teaching, producing, community media and wellness scenes under year-round sun. The city rewards expressive warmth and reinvention, both ENFJ native tongues.","Sprawl fragments community. Pick one neighborhood ecosystem and root there; ENFJ energy needs a home base, not a commute."),
  "nashville":("Nashville is the warm-community ENFJ pick: music, hospitality, faith and civic life woven together, with a social culture where gathering people is a honored skill. ENFJs often find their table, their team and their mission faster here than anywhere.","Growth has raised housing costs, and the scene can skew industry-insider. Anchor in a neighborhood and a cause, not just the nightlife."),
  "washington-dc":("Washington D.C. channels ENFJ gifts into public good: advocacy, education, policy and nonprofit leadership in a city organized around missions. For ENFJs who want their people skills to move institutions, it is the most structured option on this list.","It can feel transactional and credential-obsessed. Choose community outside work deliberately, so your heart has a non-professional home."),
  "new-orleans":("New Orleans receives ENFJ warmth like it was designed for it: communal joy, mutual aid culture, music and food as social glue. ENFJs who lead through celebration and care find a city that already believes people are the point.","Heat, storms and infrastructure strain test even generous spirits. Build resilience — savings, community, a plan — alongside the joy.")}),
"ISTJ": dict(
 intro=[
  "ISTJs choose cities the way they choose everything: by evidence, duty and whether the place keeps its promises. The best cities for ISTJs are orderly, affordable and honest — places where hard work converts into a stable life, neighbors maintain their homes, and the institutions actually function. ISTJs do not need a city to be exciting. They need it to be reliable, because their whole life strategy — show up, do it right, compound quietly — only works where the ground does not shift every year.",
  "This ranking uses the 50-city index behind our quiz, where cities carry E/N/T/J scores and an ISTJ fit score adds the introverted, sensing, thinking and judging sides, out of 40. Steady, practical, lower-cost cities rise. Your personal quiz result can differ — it weights your answers on climate, budget and pace — so use this as the type-level shortlist and let your answers confirm the details."],
 needs=[
  ("Order and predictability","Clean streets, functioning services, clear rules enforced evenly. ISTJs relax where the system works; chaos that others call vibrant reads to you as a tax."),
  ("Affordability that rewards saving","A housing market where a disciplined saver can actually buy, and a cost of living that lets your reliability become wealth instead of rent."),
  ("Respect for steady work","Employers and a culture that value tenure, accuracy and follow-through — where being the dependable one is a promotion case, not a personality quirk."),
  ("Community with roots","Neighborhoods where people stay, traditions hold and your loyalty is returned in kind over decades.")],
 day="An ISTJ day in the right city is satisfying in a way outsiders underestimate. The commute is predictable. The work is real, the expectations clear, and your competence is noticed by people whose opinion is worth having. Errands run on rails. In the evening there is a maintained home, a known restaurant, a standing commitment with people who show up — because in this city, people show up. Weekends have projects with visible progress: the garden, the workshop, the volunteer role where you are quietly indispensable. ISTJs rarely complain about a wrong city; they just absorb its disorder as personal workload, fixing and compensating until they are tired in a way sleep does not fix. The right city carries its share of the order, and your energy goes into building a life instead of propping up a place.",
 mistakes=[
  "Paying big-city prices for excitement you will not use, while the savings plan that actually motivates you stalls.",
  "Choosing a fast-changing boomtown whose rules, rents and neighborhoods rewrite themselves yearly.",
  "Ignoring community fit for a job alone: ISTJs root deeply, so the place must deserve the roots."],
 faq=[
  ("What is the best city for an ISTJ in the USA?","Omaha and Oklahoma City tie at the top of our index for ISTJs (27/40), followed by Charlotte, Indianapolis and Anchorage. All five are orderly, comparatively affordable and built around steady employers — the exact conditions where ISTJ reliability compounds."),
  ("Do ISTJs prefer suburbs or city centers?","Many ISTJs prefer a well-kept neighborhood or suburb with space, parking and quiet, within reach of a functioning city core. What matters is order and ownership potential, not density for its own sake."),
  ("What cities frustrate ISTJs?","Chaotic, expensive, constantly reinventing places where rules are suggestions and savings never get ahead of rent. ISTJs can endure them; they rarely choose to stay."),
  ("How does the quiz differ from this ranking?","This page ranks for ISTJs as a type. The quiz weights your answers — climate, budget, pace — so your free #3 city may match your practical constraints better than the type average.")],
 city_notes={
  "omaha":("Omaha is the ISTJ value proposition in city form: low costs, steady employers in finance, insurance and logistics, safe neighborhoods and a culture that respects quiet competence. In our index it is orderly and judging-friendly, and home ownership is a realistic plan rather than a lottery ticket.","Winters are cold and the scene is modest. For most ISTJs that is a feature; just confirm your industry has depth there before committing."),
  "oklahoma-city":("Oklahoma City pairs extreme affordability with fast, organized growth and a friendly, duty-respecting culture. ISTJs get room to buy, employers who value reliability, and a city visibly improving on schedule — a deeply satisfying backdrop.","Heat and tornado season are part of the contract, and you will drive. Budget for both and the math still favors you."),
  "charlotte":("Charlotte is the polished ISTJ option: banking and corporate employers, clean orderly suburbs, mild winters and a professional culture where showing up prepared is the whole game. It suits ISTJs who want career ladder plus stability in one package.","Growth brings traffic and rising prices. Choose your suburb for the commute you can sustain for a decade, not the house that photographs best."),
  "indianapolis":("Indianapolis offers ISTJs low costs, organized civic life, sports traditions and logistics-and-healthcare employment depth. It is one of the most judging-friendly cities in our index — a place that runs on schedules and keeps them.","Winters are grey and the landscape is flat. ISTJs who need mountains or coast should weight that honestly against the excellent math."),
  "anchorage":("Anchorage is the rugged ISTJ pick: self-reliant culture, orderly small-city life and wilderness that rewards preparedness. For ISTJs whose steadiness includes an outdoors streak, it offers a life where competence is visibly useful every season.","Dark winters, distance from family and higher goods prices are real. It rewards ISTJs who plan for them rather than endure them.")}),
"ISFJ": dict(
 intro=[
  "ISFJs choose a city the way they choose a home: by whether it will let them care for people well, for a long time, without being used up. The best cities for ISFJs are warm, rooted and manageable — places with strong neighborhoods, good schools and healthcare, traditions that hold, and a social culture where kindness is noticed and returned. An ISFJ in a harsh, transient, everyone-for-themselves city does not become tougher; they become quietly depleted, giving into a place that never gives back.",
  "Our ranking comes from the 50-city index behind the quiz, where cities carry E/N/T/J scores and an ISFJ fit score adds the introverted, sensing, feeling and judging sides, out of 40. Gentle, community-strong cities rise. Your personal quiz result can differ — it weights your answers on climate, budget and pace — so treat this as the type-level shortlist and let your answers refine it."],
 needs=[
  ("Rooted community","Neighborhoods where people stay, know each other and maintain traditions. ISFJs build belonging over years; the city should let those years accumulate."),
  ("Appreciation culture","You remember everyone; the right city remembers you back. Warm, polite, gratitude-normal places refill what cold, ironic ones drain."),
  ("Practical stability","Affordable housing, good schools, healthcare depth and steady employers — the infrastructure that lets an ISFJ plan a caring life without constant financial anxiety."),
  ("Manageable scale","A city you can know: familiar routes, familiar faces, a life that fits in your head. ISFJs relax where the map is mastered.")],
 day="An ISFJ day in the right city is made of small, satisfying completions. A home that runs warmly. Work — nursing, teaching, coordinating, administering — where your attentiveness is the reason things go right, and people say so. Errands in familiar places where the staff know your name. An evening with family or the friends who have become family, in a neighborhood that feels like yours because, over years, you helped make it that way. ISFJs rarely announce that a city is wrong for them. They just keep giving — to the job, the neighbors, the family — in a place that takes without returning, until the tiredness becomes the personality. The right city reciprocates. It notices the soup, the remembered birthday, the steady presence, and it answers in kind. That reciprocity is not a luxury for ISFJs; it is the whole point of the move.",
 mistakes=[
  "Moving for someone else's dream into a transient, harsh city and assuming your kindness will adapt. It will adapt by depleting.",
  "Choosing the cheapest option far from any community you know: ISFJs need a web of people, and rebuilding one takes years.",
  "Ignoring appreciation at work: an ISFJ in an ungrateful institution in a lovely city will still burn out."],
 faq=[
  ("What is the best city for an ISFJ in the USA?","San Antonio, Omaha and Charleston tie at the top of our index for ISFJs (23/40), with Oklahoma City and Salt Lake City close behind. All five combine rooted community, practical affordability and a culture that values care and tradition."),
  ("Do ISFJs prefer small cities?","ISFJs often prefer a manageable city or a rooted neighborhood inside a larger one — somewhere the map can be mastered and faces become familiar. Pure anonymity is rarely the goal."),
  ("What cities drain ISFJs most?","Transient, harsh, status-driven places where kindness is invisible and community never forms. ISFJs give there until they are empty, then blame themselves."),
  ("How does the quiz differ from this list?","This page ranks for ISFJs as a type. The quiz weights your answers on climate, budget and pace, so your free #3 city may fit your family and work reality better than the type average.")],
 city_notes={
  "san-antonio":("San Antonio is built on the things ISFJs value: family, heritage, faith and neighborhood life, at a cost of living that lets a caring career support a real home. The River Walk gets the photos; the rooted residential culture is why ISFJs stay.","Texas heat is serious and you will drive. Choose your neighborhood for community and commute together, and summer becomes manageable."),
  "omaha":("Omaha gives ISFJs safe neighborhoods, steady healthcare and insurance employment, low costs and a polite, family-centered culture where reliability and kindness are the local currency. It is a city where an ISFJ life compounds quietly and well.","Winters are cold and entertainment is modest. For most ISFJs the trade favors home, savings and community — confirm it favors yours."),
  "charleston":("Charleston pairs ISFJ values with beauty: manners, tradition, historic streets and a hospitality culture that formally appreciates exactly what ISFJs do naturally. Healthcare and education employers give caring work real depth here.","Tourism and housing costs pressure the center. ISFJs root best in the residential neighborhoods beyond the postcard — explore those first."),
  "oklahoma-city":("Oklahoma City offers ISFJs affordability, friendliness and fast-improving civic life, with healthcare and education employers who need exactly your steadiness. It is a place where buying a home and joining a community are both realistic in year one.","Heat, storms and driving are the trade-offs. The friendliness is genuine, which for ISFJs offsets more than outsiders expect."),
  "salt-lake-city":("Salt Lake City is orderly, clean, family-oriented and surrounded by mountains — a combination that lets ISFJs build a stable, caring life with nature as the weekend reset. Community institutions are strong and neighborhoods are well kept.","The dominant religious culture shapes social life; many ISFJs of all backgrounds thrive there, but visit and feel the fit honestly before moving.")}),
"ESTJ": dict(
 intro=[
  "ESTJs want a city that works — and rewards the people who make it work. The best cities for ESTJs are organized, opportunity-rich and respectfully traditional: places with clear ladders, functioning institutions, and a culture where directness and follow-through are leadership material. ESTJs chafe in cities where everything is improvised, rules are decorative and achievement is treated with suspicion. Give an ESTJ a well-run metro with room to build, manage and own, and they will become part of its backbone within a year.",
  "This ranking uses the 50-city index behind our quiz, where cities carry E/N/T/J scores and an ESTJ fit score adds the extroverted, sensing, thinking and judging sides, out of 40. Business-forward, orderly cities rise. Your personal quiz result can differ — it weights your answers on budget, climate and pace — so use this as the type-level shortlist and let your answers settle the final order."],
 needs=[
  ("Clear ladders and ownership paths","ESTJs need institutions with real hierarchy and markets where managing well converts into equity, title and autonomy. Flat, vague organizations waste you."),
  ("Order that functions","Clean, safe, well-administered cities where permits, roads and schools behave. You will organize your corner regardless; the city should not fight you."),
  ("Respect for directness","A culture where saying the thing plainly is efficiency, not offense. ESTJs lead best where communication is honest and meetings end with owners and deadlines."),
  ("Family-grade infrastructure","Good schools, housing you can own, healthcare and community institutions — ESTJs build for the long term and want a city doing the same.")],
 day="An ESTJ day in the right city runs like a well-kept ledger. Morning: a team that shows up prepared, because the culture expects it. Midday: decisions made, owners assigned, deadlines real. Afternoon: visible progress — the project, the business, the department measurably better than last quarter. Evening: family, community, the board or team you help run, in a neighborhood that reflects the order you value. ESTJs in the wrong city spend their leadership energy compensating for civic dysfunction — chasing services, fighting disorder, managing around chaos — and call it normal. In the right city, that same energy goes into building: the company, the career, the community institution with your name on the plaque. The difference over twenty years is not small.",
 mistakes=[
  "Choosing the trendy, improvisational city where your organizing gift reads as rigidity and every system fights you.",
  "Overpaying for prestige housing in a market where ownership math never closes; ESTJs respect leverage, so run it.",
  "Ignoring schools and community institutions in the move: you will end up running them, so pick ones worth running."],
 faq=[
  ("What is the best city for an ESTJ in the USA?","Dallas tops our index for ESTJs (31/40), followed by Oklahoma City, New York City, Chicago and Washington D.C. Dallas combines business scale, order and ownership-friendly costs; the coastal options add scale at a price."),
  ("Do ESTJs prefer suburbs or downtowns?","Many ESTJs prefer a well-run suburb or orderly neighborhood with space to own and institutions to lead, within reach of a business core. What matters is function and ownership, not buzz."),
  ("What cities frustrate ESTJs?","Disorganized, rule-optional places where achievement is resented and nothing is maintained. ESTJs will try to fix them personally, then leave."),
  ("How does the quiz differ from this ranking?","This page ranks for ESTJs as a type. The quiz weights your answers on budget, climate and pace, so your free #3 city may match your practical constraints better than the type average.")],
 city_notes={
  "dallas":("Dallas is the ESTJ capital of our index: business is king, organizations are legible, and ownership — of a home, a company, a career ladder — is genuinely attainable. The culture respects directness, scale and getting things done, which is your native language.","Heat and sprawl require planning. Choose your suburb and commute like the long-term decision it is, and Dallas rewards the discipline."),
  "oklahoma-city":("Oklahoma City gives ESTJs affordability, organized growth and a friendly, achievement-respecting culture where a capable manager becomes a civic figure fast. The math on housing and business costs lets ESTJ building energy go further here than almost anywhere.","Heat, storms and a smaller corporate ceiling are the trades. For owners and operators, the upside usually wins."),
  "nyc":("New York offers ESTJs maximum scale: the biggest ladders, the most legible hierarchies and a culture that respects results over feelings. If your ambition needs the largest possible arena, this is it.","Costs punish everyone, including the organized. New York works for ESTJs with a clear edge and a budget they actually enforce."),
  "chicago":("Chicago pairs big-city business depth with Midwest work ethic: architecture, logistics, finance and neighborhoods that still function like communities. ESTJs get scale without coastal prices, in a city that respects grit and follow-through.","Winters are a serious line item, and city finances are a perennial topic. The value proposition remains strong for ESTJs who dress for both."),
  "washington-dc":("Washington D.C. is the most judging-friendly city in our index: institutional, credentialed and organized around long games. ESTJs in government, contracting, law and associations find ladders everywhere and directness respected.","It is a company town. If your industry sits outside the federal orbit, weigh whether the structure serves you or just surrounds you.")}),
"ESFJ": dict(
 intro=[
  "ESFJs choose a city by its table: who gathers, how often, and whether there is a seat with their name on it. The best cities for ESFJs are warm, social and tradition-rich — places with strong neighborhoods, schools, teams and celebrations, where hosting and remembering and showing up are honored skills. An ESFJ in a cold, anonymous, irony-first city does not become cooler; they become lonely in a way that surprises them, because their gift needs recipients.",
  "Our ranking comes from the 50-city index behind the quiz, where cities carry E/N/T/J scores and an ESFJ fit score adds the extroverted, sensing, feeling and judging sides, out of 40. Warm, community-strong cities rise. Your personal quiz result can differ — it weights your answers on climate, budget and pace — so treat this as the type-level shortlist and let your answers refine it."],
 needs=[
  ("Gathering culture","Neighborhoods, schools, faith and civic groups, teams and festivals — ESFJs need ready-made tables to join, then improve. A city with no gathering infrastructure starves you."),
  ("Warmth that reciprocates","You host, remember and check in. The right city notices and returns it; appreciation is fuel, not vanity, for ESFJs."),
  ("Family-grade practicality","Housing you can own, good schools, healthcare and steady people-centered employers. ESFJs build a life meant to be shared, and the math should allow it."),
  ("Traditions that hold","Holidays, rituals, local pride — ESFJs maintain the calendar of a community. Cities that keep their traditions give that gift somewhere to live.")],
 day="An ESFJ day in the right city is full of faces. Morning greetings that are genuine. Work — teaching, coordinating, hosting, caring, selling with a human touch — where your warmth is the reason people return. Afternoon errands in places that know you. Evening: the table you set, the team you organized, the friend whose hard week you remembered and quietly fixed with food and presence. ESFJs in the wrong city keep hosting into a void: invitations declined by a culture too busy or too cool, kindness unreturned, traditions nobody else maintains. The tiredness that follows is not social fatigue; it is unreciprocated love. In the right city, the calendar fills itself, appreciation flows back, and the ESFJ becomes what they were built to be — the heart of a place, with the place's heart beating back.",
 mistakes=[
  "Choosing the prestigious, cold city and assuming your warmth will thaw it. It might, in twenty years, at your expense.",
  "Moving far from every person you know without a gathering plan: ESFJs need a table in month one, not year three.",
  "Ignoring housing math: ESFJs need a home that can hold people, in a market that lets them own it."],
 faq=[
  ("What is the best city for an ESFJ in the USA?","San Antonio and Charleston tie at the top of our index for ESFJs (27/40), followed by Miami, Oklahoma City and Nashville. All five combine warmth, gathering culture and practical family infrastructure, each with a different climate and flavor."),
  ("Do ESFJs need to live near family?","Many ESFJs thrive near family, but what they truly need is a functioning table — a community that gathers and reciprocates. A warm city with strong institutions can become family; a cold one near relatives can still feel empty."),
  ("What cities drain ESFJs?","Anonymous, irony-first, transient places where hosting is unreturned and traditions are mocked. ESFJs over-give there until they burn out."),
  ("How does the quiz differ from this list?","This page ranks for ESFJs as a type. The quiz weights your answers on climate, budget and pace, so your free #3 city may fit your family reality better than the type average.")],
 city_notes={
  "san-antonio":("San Antonio runs on ESFJ values: family, heritage, hospitality and neighborhood life, at prices that let a people-centered career own a home with room for everyone. Fiestas, food and multi-generational tables are the civic operating system.","Texas heat and driving are the trades. ESFJs who build their table early find the warmth — social and literal — mostly upside."),
  "charleston":("Charleston formally honors what ESFJs do naturally: manners, hosting, tradition and making people feel they belong. Historic beauty, hospitality and healthcare employers, and a social calendar with real rituals make it a natural ESFJ home.","Tourism and housing costs press the center. Root in the residential neighborhoods where community actually lives."),
  "miami":("Miami gives ESFJs warmth at full volume: expressive, social, celebration-forward culture where gathering people is the point of the city. For ESFJs in hospitality, events, education or care, the appreciation flows freely here.","Costs and climate extremes are real. Anchor in one genuine community so the social energy compounds instead of scattering."),
  "oklahoma-city":("Oklahoma City offers ESFJs friendliness, affordability and fast-improving civic life — a place where buying the house, joining the community and becoming a known, appreciated neighbor all happen quickly.","Heat and storms are part of the deal. The reciprocity of the culture offsets more than outsiders expect."),
  "nashville":("Nashville weaves music, hospitality, faith and civic life into a gathering culture ESFJs recognize instantly. Tables fill fast here, appreciation is spoken aloud, and people-centered work — education, health, events — has real depth.","Growth has raised costs and insider dynamics. Anchor in a neighborhood and a cause, and Nashville returns your warmth with interest.")}),
"ISTP": dict(
 intro=[
  "ISTPs want a city with tools, terrain and room to be left alone. The best cities for ISTPs offer hands-on work that pays, garages and trails in equal measure, and a social culture with zero penalty for silence. ISTPs do not need a scene; they need problems worth fixing and a landscape worth moving through. In a city of meetings, status games and concrete without escape, an ISTP does not complain — they just quietly check out, which is worse.",
  "This ranking uses the 50-city index behind our quiz, where cities carry E/N/T/J scores and an ISTP fit score adds the introverted, sensing, thinking and perceiving sides, out of 40. Rugged, practical, outdoors-adjacent cities rise. Your personal quiz result can differ — it weights your answers on climate, budget and pace — so use this as the type-level shortlist and let your answers confirm it."],
 needs=[
  ("Hands-on economy","Trades, technical roles, aviation, energy, healthcare technology, field work — ISTPs need employers who pay for competence with real things, not slide decks."),
  ("Terrain within reach","Mountains, desert, water or snow close enough for a weekday escape. For ISTPs, outdoor access is not recreation; it is regulation."),
  ("Space to tinker","A garage, a yard, a workshop, affordable square footage. ISTP hobbies need physical room, and rent per square foot is a quality-of-life metric."),
  ("Low social tax","A culture where competence speaks and small talk is optional. ISTPs bond over shared activity; the city should supply activities, not obligations.")],
 day="An ISTP day in the right city is mostly motion and quiet satisfaction. Work that uses your hands and your head in the same hour — diagnosing, building, flying, fixing — with a result you can point to. Lunch without a meeting about lunch. An afternoon that might end on a trail, a river, a bike or under a vehicle you chose to be under. Evening: food, maybe one or two people who communicate in the same low-bandwidth way, and no performance required of anyone. ISTPs in the wrong city — expensive, indoor, status-driven — often look fine from outside while the actual life drains out of the week. The fix is rarely a new personality. It is terrain, tools and a cost of living that leaves time to use both.",
 mistakes=[
  "Paying coastal rent for a garage-less apartment and calling the resulting restlessness a motivation problem.",
  "Choosing a city with no terrain access: ISTPs who cannot get outside regularly feel it in their sleep and temper.",
  "Taking the management promotion in a place with no hands-on economy to return to. Keep an exit to real work."],
 faq=[
  ("What is the best city for an ISTP in the USA?","Anchorage tops our index for ISTPs (24/40), followed by Tucson, Reno, Honolulu and Pittsburgh. All five combine practical work, outdoor access and low social tax, at very different climates and costs."),
  ("Do ISTPs prefer rural areas?","Many ISTPs like the edge of a practical city: space and terrain, with employers and parts stores in reach. Pure rural life suits some; most want the option of both."),
  ("What cities frustrate ISTPs?","Expensive, indoor, meeting-heavy status cities with no terrain and no garage. ISTPs endure them for money, then leave the moment the math allows."),
  ("How does the quiz differ from this ranking?","This page ranks for ISTPs as a type. The quiz weights your answers on climate, budget and pace, so your free #3 city may match your trade and terrain preferences better than the type average.")],
 city_notes={
  "anchorage":("Anchorage is the ISTP archetype in our index: rugged, self-reliant, outdoors-obsessed, with aviation, energy and trades employment and wilderness that starts where the pavement ends. Competence is the local respect currency, and silence needs no explanation.","Dark winters, distance and higher goods prices are the contract. ISTPs who prepare — gear, savings, a winter activity — tend to thrive; those who wing it, leave."),
  "tucson":("Tucson gives ISTPs desert terrain, low costs, a university and aerospace-and-optics employment, in a laid-back city that never asks why you would rather be in the mountains. Garage space is affordable and the riding and hiking seasons are long.","Heat shapes the schedule: dawn starts, shade strategy, water discipline. ISTPs adapt fast; just do not pretend July is April."),
  "reno":("Reno pairs practical work — logistics, gaming tech, manufacturing — with Lake Tahoe and Sierra terrain in day-trip range, at costs that still allow a house with a garage. It is a working city that plays outside, which is the ISTP formula.","The casino layer is not the whole city; live in the residential and outdoor-facing parts. Wildfire smoke seasons are worth researching."),
  "honolulu":("Honolulu offers ISTPs ocean terrain year-round: surf, dive, hike and sail in a city with aviation, maritime and technical work. For ISTPs whose regulation comes from water, it is the warm-climate answer on this list.","Island costs and distance are serious. It works best with a trade or technical role secured before the move, not hoped for after."),
  "pittsburgh":("Pittsburgh is the affordable ISTP city: gritty, practical, hills and rivers, with healthcare, tech and trades employment and housing that still allows a workshop. The culture respects people who can fix things, because it was built by them.","Grey winters and hills are part of the deal. The value — space, work, low social tax — is hard to beat east of the Mississippi.")}),
"ISFP": dict(
 intro=[
  "ISFPs choose a city the way they choose everything: by how it feels in the body. The best cities for ISFPs are beautiful, gentle and sensory — places with good light, good food, nature woven into daily life and a culture that lets people be quietly themselves. ISFPs wilt in harsh, ugly, status-obsessed environments, not because they are fragile but because their whole instrument is tuned to atmosphere. Put an ISFP somewhere lovely and kind, and the creativity, warmth and ease that define the type come back online.",
  "Our ranking comes from the 50-city index behind the quiz, where cities carry E/N/T/J scores and an ISFP fit score adds the introverted, sensing, feeling and perceiving sides, out of 40. Beautiful, laid-back cities rise. Your personal quiz result can differ — it weights your answers on climate, budget and pace — so treat this as the type-level shortlist and let your answers refine it."],
 needs=[
  ("Beauty in daily life","Light, landscape, architecture, gardens, water. ISFPs are fed by their surroundings; a beautiful ordinary Tuesday is a creative input, not a luxury."),
  ("Gentle social texture","Kind, non-judgmental, low-pressure people. ISFPs open up where nobody is performing or competing, and close down where everything is a ranking."),
  ("Sensory richness","Food scenes, markets, music, craft, nature — ISFPs experience life through the senses and need a city that stocks them."),
  ("Freedom with affordability","Rent that allows creative work and spontaneous days. ISFPs need slack in the schedule and the budget to follow the light.")],
 day="An ISFP day in the right city is quiet on paper and rich in person. Morning light worth waking for. Work — design, care, craft, food, animals, images — done with your hands and your taste, for people who notice quality. A market, a garden, a shoreline or a trail folded into an ordinary afternoon. Evening with a few kind people, good food, music, no one keeping score. ISFPs in the wrong city often describe themselves as unmotivated, when the truth is atmospheric: harsh light, harsh people and no beauty in the daily loop will mute anyone whose gift is sensitivity. Change the atmosphere and the same person becomes prolific, warm and quietly joyful. For ISFPs, environment is not backdrop. It is the medium they work in.",
 mistakes=[
  "Choosing the high-status, harsh city for career logic and wondering why the creativity went quiet.",
  "Paying so much rent that every day becomes survival work with no sensory slack left.",
  "Isolating in beauty: ISFPs still need a few kind people and a creative community, not just a view."],
 faq=[
  ("What is the best city for an ISFP in the USA?","Portland and Honolulu tie at the top of our index for ISFPs (22/40), followed by Asheville, Miami and Savannah. Portland is the gentle-arts option, Honolulu the ocean-beauty option, Asheville the mountain option — climate and budget usually decide."),
  ("Do ISFPs like big cities?","ISFPs can love a big city's food, art and anonymity if their neighborhood is gentle and beautiful. What drains them is harshness and cost pressure, not size itself."),
  ("What cities drain ISFPs?","Ugly, aggressive, status-ranked places where sensitivity is mocked and rent forces soul-deadening work. ISFPs go quiet there, then leave."),
  ("How does the quiz differ from this list?","This page ranks for ISFPs as a type. The quiz weights your answers on climate, budget and pace, so your free #3 city may match your sensory preferences better than the type average.")],
 city_notes={
  "portland":("Portland stocks the ISFP habitat: gardens, indie craft, food carts, rainy green beauty and a culture where being a gentle weirdo is unremarkable. It is among the most introverted and feeling-friendly cities in our index, with nature in every direction.","Grey months are long and urban problems are visible. Visit in winter and choose a neighborhood for beauty and calm, not just rent."),
  "honolulu":("Honolulu is sensory abundance: ocean, light, flowers, food cultures layered over generations, and an aloha social texture that matches ISFP gentleness. For ISFPs regulated by water and warmth, it is the top of the list in every sense.","Island costs are the highest on this list. It works best with income secured and a simple, outdoor-centered life that does not need much stuff."),
  "asheville":("Asheville wraps ISFPs in Blue Ridge beauty and a craft culture that honors handmade things and slow days. Trails, markets, music and kind, creative people make ordinary life feel textured rather than endured.","Tourism inflates the center and wages lag. Root in the neighborhoods and the maker community, and run the budget with care."),
  "miami":("Miami is the vibrant ISFP option: color, warmth, food, music and expressive culture in a city that celebrates sensory life out loud. ISFPs whose creativity is social and visual often bloom here.","Costs, heat and intensity are real. Anchor in a gentler neighborhood and a kind community so the vibrancy feeds rather than floods you."),
  "savannah":("Savannah offers ISFPs moss-draped beauty, historic streets, an arts college infusing creative energy and a slow, gracious pace. It is a city that looks like an ISFP feels on a good day — soft light, deep roots, no hurry.","Heat, humidity and a smaller job market are the trades. Remote or creative income turns Savannah from lovely to sustainable.")}),
"ESTP": dict(
 intro=[
  "ESTPs want a city with a pulse and a scoreboard. The best cities for ESTPs are fast, social and opportunity-dense: places where deals, games, scenes and action are available daily, and where being bold and charming is a career strategy rather than a personality flaw. ESTPs suffocate in slow, cautious, theory-first places where nothing happens and nobody is allowed to just do the thing. Give an ESTP a city that moves at their speed, and their energy becomes income, influence and stories in roughly that order.",
  "This ranking uses the 50-city index behind our quiz, where cities carry E/N/T/J scores and an ESTP fit score adds the extroverted, sensing, thinking and perceiving sides, out of 40. High-energy, action-forward cities rise. Your personal quiz result can differ — it weights your answers on budget, climate and pace — so use this as the type-level shortlist and let your answers confirm it."],
 needs=[
  ("Action density","Events, sports, nightlife, deals, people in motion. ESTPs are fueled by stimulus; a city that goes quiet at nine will feel like a waiting room."),
  ("Fast-feedback work","Sales, trading, hospitality, sports, media, startups, emergency and field roles — ESTPs need scoreboards that update daily, not annual reviews."),
  ("Social open doors","A culture where strangers talk, networks form fast and charisma opens rooms. ESTPs build opportunity through people; the city should let them."),
  ("Sunshine or its equivalent","Many ESTPs run on outdoor, physical life. If the climate is cold, the indoor action has to be exceptional.")],
 day="An ESTP day in the right city has momentum from the first hour. A workout, a deal, a room worked, a problem solved by walking into it rather than scheduling a meeting about it. Afternoon brings a new contact, a negotiation, a game, a plan forming for tonight. Evening is people, motion and the pleasant sense that the city is keeping up with you for once. ESTPs in the wrong city manufacture stimulation — drama, risk, conflict — because the environment supplies none, and then get labeled as the problem. In the right city, the same appetite is an asset: the closer, the host, the operator everyone calls when it needs to happen today. The only real danger is the absence of a brake. The best ESTP cities pair action with just enough structure — a business, a team, a training schedule — to turn thrills into assets.",
 mistakes=[
  "Choosing the quiet, sensible city for savings and then spending the savings on escaping it every weekend.",
  "Confusing a party scene with an opportunity scene: ESTPs need rooms where money and influence move, not just crowds.",
  "No brake installed: in a high-action city, ESTPs without one financial and one health routine eventually pay full price."],
 faq=[
  ("What is the best city for an ESTP in the USA?","Las Vegas tops our index for ESTPs (29/40), followed by Miami, Reno, San Diego and Honolulu. Las Vegas and Miami offer maximum action density; San Diego and Honolulu pair action with outdoor, physical life."),
  ("Do ESTPs need a big city?","ESTPs need action density more than size. A mid-sized city with sports, tourism, sales or hospitality energy can beat a giant quiet metro. Reno on this list is the proof."),
  ("What cities bore ESTPs most?","Slow, cautious, indoor, theory-first places where spontaneity is treated as recklessness. ESTPs will create their own stimulation there, and it rarely ends as a compliment."),
  ("How does the quiz differ from this ranking?","This page ranks for ESTPs as a type. The quiz weights your answers on budget, climate and pace, so your free #3 city may match your industry and lifestyle better than the type average.")],
 city_notes={
  "las-vegas":("Las Vegas is the ESTP capital of our index: a 24-hour action economy built on risk, showmanship, negotiation and reading people — your exact skill set, monetized. Hospitality, entertainment, sales and startups all reward the ESTP operating system here.","The city amplifies impulses without discrimination. ESTPs who install brakes — money rules, sleep, training — keep the upside; those who do not, fund the house."),
  "miami":("Miami gives ESTPs international energy, warm weather, expressive social culture and deal flow across hospitality, real estate, media and events. Charisma is currency and the scoreboard updates nightly.","Costs and climate extremes are real. Anchor in one industry and one neighborhood so the action compounds into a career, not just stories."),
  "reno":("Reno is the ESTP value pick: gaming and logistics action, lower costs than Vegas or Miami, and Sierra terrain — skiing, riding, lake days — for the physical half of the ESTP engine. Action plus outdoors at a sustainable price.","It is smaller, and wildfire smoke seasons happen. For ESTPs who want action without coastal burn rate, the math is excellent."),
  "san-diego":("San Diego pairs ESTP action with outdoor physical life: surf, sport, military-and-biotech employment, and a social scene that lives outside year-round. It suits ESTPs whose energy is athletic as much as social.","Housing costs are the tax. It works best with a strong income lane — sales, tech, health, trades — secured early."),
  "honolulu":("Honolulu offers ESTPs ocean action daily — surf, dive, sail, compete — inside a tourism economy that rewards hosts, operators and closers. Warmth and motion, all year, with aloha softening the edges.","Island costs and distance are serious. Arrive with work lined up; the action is abundant, the margin for error is not.")}),
"ESFP": dict(
 intro=[
  "ESFPs want a city that feels like a celebration they are invited to — daily. The best cities for ESFPs are warm, social and sensory: places with music, food, color, people who gather easily and a culture that treats joy as a serious value. ESFPs dim in cold, quiet, judgment-heavy places where enthusiasm is treated as noise. In the right city, an ESFP's gift — making ordinary life feel like an occasion — is recognized, reciprocated and often paid for.",
  "Our ranking comes from the 50-city index behind the quiz, where cities carry E/N/T/J scores and an ESFP fit score adds the extroverted, sensing, feeling and perceiving sides, out of 40. Warm, vibrant, people-forward cities rise. Your personal quiz result can differ — it weights your answers on budget, climate and pace — so treat this as the type-level shortlist and let your answers refine it."],
 needs=[
  ("Gathering energy","Festivals, nightlife, sports, markets, patios — ESFPs need a city where people are out, together, often. A place that socializes indoors in private will starve you."),
  ("Appreciation for joy","A culture that celebrates expressiveness instead of tolerating it. ESFPs give energy generously; the city should give it back."),
  ("Sensory richness","Food, music, color, weather that invites being outside. ESFPs live through the senses and need them stocked."),
  ("People-facing work","Hospitality, events, sales, media, teaching, care — roles where your warmth is the product and the scoreboard is human.")],
 day="An ESFP day in the right city sparkles at the edges. Morning in a place that is already awake and glad about it. Work with people in it — hosting, helping, selling, performing, teaching — where your energy is the reason the room works. Afternoon errands that turn into conversations. Evening: music, food, friends, maybe dancing, definitely laughter, in a city that does not need a special occasion to gather. ESFPs in the wrong city keep trying to start the party in a place that has voted against parties, and slowly conclude that they are too much. They are not too much; they are mismatched. In the right city, their volume is the local volume, their generosity is reciprocated, and the same energy that got them labeled becomes the reason they are hired, invited and loved.",
 mistakes=[
  "Choosing the quiet, sensible city for someone else's plan and dimming for years before admitting it.",
  "Chasing nightlife without community: ESFPs need recurring people who know and appreciate them, not just crowds.",
  "Ignoring the boring-money system: in a celebration city, ESFPs need automatic savings before the fun starts, not after."],
 faq=[
  ("What is the best city for an ESFP in the USA?","Miami tops our index for ESFPs (29/40), followed by Las Vegas, Honolulu, Los Angeles and Nashville. Miami combines warmth, expressiveness and gathering culture at full volume; Nashville is the friendlier, music-centered option."),
  ("Do ESFPs need a big city?","ESFPs need gathering density more than size. A warm mid-sized city with festivals, sports and a social culture can beat a giant cold metro. What matters is people, out together, often."),
  ("What cities drain ESFPs?","Cold, quiet, judgment-heavy places where enthusiasm is treated as immaturity. ESFPs dim there and often blame themselves."),
  ("How does the quiz differ from this list?","This page ranks for ESFPs as a type. The quiz weights your answers on budget, climate and pace, so your free #3 city may fit your work and wallet better than the type average.")],
 city_notes={
  "miami":("Miami is the ESFP capital of our index: neon, warmth, music, food and an expressive international culture that treats celebration as a civic duty. For ESFPs in hospitality, events, media or sales, your natural energy is the local currency.","Costs and climate extremes are real, and scenes can turn transactional. Anchor in one genuine community so the joy compounds."),
  "las-vegas":("Las Vegas runs on ESFP fuel: showmanship, hosting, nightlife and a 24-hour stage where making people feel like stars is literally the economy. ESFPs who work the room professionally find endless rooms here.","The city amplifies impulses. Install the boring systems — automatic savings, sleep, one steady community — before you need them."),
  "honolulu":("Honolulu gives ESFPs warm ocean life, aloha social texture and a tourism economy that pays for warmth and hosting. Days are sensory and social by default, which is the ESFP operating system.","Island costs are the highest on this list. Secure people-facing work first, then let the island do the rest."),
  "los-angeles":("Los Angeles offers ESFPs scale: every scene, stage and audience exists, under sunshine that keeps social life outdoors. If your joy needs a platform — performance, content, events, hospitality — LA is the largest one available.","Sprawl fragments the party. Pick a neighborhood village and root there; ESFP energy needs a home crowd."),
  "nashville":("Nashville is the warm-hearted ESFP pick: live music as a civic religion, hospitality culture, and a social scene where gathering and appreciating people is honored work. ESFPs find their table and their stage quickly here.","Growth has raised costs. Anchor in a neighborhood and a community, and Nashville returns your energy with interest.")}),
}

EMAIL_FORM = """
<div class="card" style="margin:36px 0">
<h3 style="margin-top:0">Get city-match tips by email</h3>
<p class="small">One short email when we publish a new city guide or relocation checklist. No spam, no selling your address.</p>
<form class="email-capture" data-source="{source}">
<p><input type="email" name="email" required placeholder="you@example.com" autocomplete="email" style="min-width:260px">
<button class="btn" type="submit">Email me</button></p>
<label class="small" style="display:block;max-width:640px"><input type="checkbox" name="optin" required>
 Yes, email me city-match tips. I agree to the <a href="/privacy/">Privacy Policy</a>.
 We store your email address only to send these emails, and you can unsubscribe anytime by replying to any email.</label>
<p class="small email-msg" aria-live="polite"></p>
</form></div>
<script>
document.querySelectorAll('.email-capture').forEach(function(f){{
 if(f.dataset.bound) return; f.dataset.bound='1';
 f.addEventListener('submit',function(e){{e.preventDefault();
  var msg=f.querySelector('.email-msg'); msg.textContent='Saving\\u2026';
  fetch('/api/email-capture',{{method:'POST',headers:{{'Content-Type':'application/json'}},
   body:JSON.stringify({{email:f.email.value,optIn:f.optin.checked,source:f.dataset.source}})}})
  .then(function(r){{return r.json();}})
  .then(function(d){{msg.textContent=d.ok?'Saved \\u2014 check your inbox soon.':'Could not save: '+(d.error||'try again');}})
  .catch(function(){{msg.textContent='Could not save right now. Please try again.';}});
 }});
}});
</script>
"""

def city_table(cities, t=None):
    rows = ""
    for i, c in enumerate(cities, 1):
        score = f"{fit(c,t)}/40" if t else f"E {c['E']}/10"
        rows += (f"<tr><td>{i}</td><td><b>{c['name']}, {c['state']}</b></td><td>{score}</td>"
                 f"<td>{c['vibe']}</td><td>{c['budget']}</td><td>{c['climate']}</td>"
                 f"<td>{'car helpful' if c['car'] else 'transit-friendly'}</td></tr>")
    return ("<div class='chartwrap'><table><tr><th>#</th><th>City</th><th>Fit</th><th>Vibe</th>"
            f"<th>Budget</th><th>Climate</th><th>Getting around</th></tr>{rows}</table></div>")

def type_page_body(code, BY, CODES):
    t = BY[code]; nick, group, color = t[1], t[2], t[3]
    content = TYPE_CONTENT[code]
    top = ranked(code, 5)
    others = [c for c in CODES if c != code]
    body = f"<p class='lede'>{content['intro'][0]}</p><p>{content['intro'][1]}</p>"
    body += (f"<p><a class='btn-city' href='/quiz/'>Take the free city quiz</a> "
             f"<a class='btn2' href='/mbti/{code.lower()}/'>{code} full guide</a> "
             f"<a class='btn2' href='/pricing/'>Pricing — #3 free, unlock #1 &amp; #2</a></p>")
    body += f"<h2>Best cities for {code}: the top 5</h2>" + city_table(top, code)
    body += ("<p class='small'>Fit scores come from our 50-city index (the same E/N/T/J city scores behind the "
             "<a href='/quiz/'>city match quiz</a>), summed in the direction of your type, out of 40. "
             "Budget, climate and vibe tags are the index's own. Your personal ranking weights your answers, "
             "so your #3 free city — and the #1 and #2 in the $9.99 report — may differ from this type-level list.</p>")
    for i, c in enumerate(top, 1):
        why, watch = content["city_notes"][c["id"]]
        body += f"<h3>{i}. {c['name']}, {c['state']} — {fit(c,code)}/40</h3><p>{why}</p>"
        body += (f"<p>{c['desc']} In practical terms: {BUDGET[c['budget']]}, {CLIMATE[c['climate']]}, "
                 f"a {c['vibe']} daily vibe, and {'you will probably want a car' if c['car'] else 'you can plausibly live without a car'}.</p>")
        body += f"<p><b>Watch out:</b> {watch}</p>"
    body += f"<h2>What {code}s actually need from a city</h2>"
    for h, txt in content["needs"]:
        body += f"<h3>{h}</h3><p>{txt}</p>"
    body += f"<h2>A good {code} day, in the right city</h2><p>{content['day']}</p>"
    body += f"<h2>How to choose between these {code} cities</h2>"
    body += (f"<p>Start with the constraint that bites hardest. If budget decides, sort the table by the budget column and "
             f"be honest about which tier your income supports without forcing work that fights your wiring — for a {code}, "
             f"that trade usually costs more than the city pays back. If climate decides, visit your top pick in its worst "
             f"season, not its best: a long weekend in the hard month tells you more than a festival week ever will. "
             f"If work decides, check employer depth in your actual field, not the city's general reputation, and talk to "
             f"two people doing your job there before you sign anything. Then run the neighborhood test: pick the two or "
             f"three neighborhoods you could actually afford, walk them at different hours, buy groceries, ride the commute, "
             f"and notice whether daily life there feels like relief or like effort. {code}s are unusually sensitive to that "
             f"signal, and it is usually right. Finally, take the <a href='/quiz/'>free quiz</a>: your answers weight pace, "
             f"budget and lifestyle in ways a type-level list cannot, your #3 city is free to see, and the "
             f"<a href='/pricing/'>$9.99 report</a> unlocks your #1 and #2 with neighborhood picks and a relocation plan "
             f"if you want the full picture before committing.</p>")
    body += (f"<p>One more filter before the shortlist hardens: rent. A city can fit a {code} perfectly and still eat the salary that makes the lifestyle possible, so "
             f"<a href='https://citycost.app/'>compare what each shortlisted city would cost you</a> — equivalent salary, median rent, the works — while you are still choosing, not after you have signed.</p>")
    body += f"<h2>Common {code} relocation mistakes</h2><ul>"
    body += "".join(f"<li>{m}</li>" for m in content["mistakes"]) + "</ul>"
    body += EMAIL_FORM.format(source=f"best-cities-{code.lower()}")
    body += f"<h2>Best cities for {code}: FAQ</h2>" + faq_html(content["faq"])
    body += (f"<h2>Keep exploring</h2><p>Read the <a href='/mbti/{code.lower()}/'>{code} personality guide</a>, "
             f"check <a href='/best-careers-for-{code.lower()}/'>best careers for {code}</a>, compare "
             f"<a href='/introvert-vs-extrovert-cities/'>introvert vs extrovert cities</a>, plan the move with our "
             f"<a href='/mbti-relocation-guide/'>MBTI relocation guide</a>, or take the "
             f"<a href='/quiz/'>free city match quiz</a> and see your #3 city free.</p>")
    body += ("<p class='small'>Best cities for other types: " +
             " · ".join(f"<a href='/best-cities-for-{c.lower()}/'>{c}</a>" for c in others) + "</p>")
    return body

def register(page, BY, CODES):
    # ---- 16 best-cities pages ----
    for code in CODES:
        t = BY[code]
        top = ranked(code, 5)
        names = ", ".join(c["name"] for c in top[:3])
        page(f"/best-cities-for-{code.lower()}/",
             f"Best Cities for {code} to Live — Top 5 Ranked",
             f"The best cities for {code} ({t[1]}): {names} and more, ranked from our 50-city index with fit scores, budget, climate and what to watch out for.",
             type_page_body(code, BY, CODES),
             extra=faq_schema(TYPE_CONTENT[code]["faq"]) + '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"ItemList","name":f"Best cities for {code} to live","itemListOrder":"https://schema.org/ItemListOrderDescending","numberOfItems":5,"itemListElement":[{"@type":"ListItem","position":i+1,"name":f"{x['name']}, {x['state']}"} for i,x in enumerate(top)]}) + '</script>',
             hero=(t[2] + " · City Guide", f"Best Cities for <em>{code}</em>",
                   f"Where {t[1]}s actually thrive — top 5 from our 50-city index, with fit scores. "
                   f"Your #3 personal match is free in the quiz."))

    introverts = sorted(CITIES, key=lambda c: (c["E"], c["name"]))[:10]
    extroverts = sorted(CITIES, key=lambda c: (-c["E"], c["name"]))[:10]

    # ---- most introverted cities ----
    faq = [
      ("What is the most introverted city in the USA?",
       "On our 50-city index, Portland, Santa Fe, Burlington and Anchorage tie as the most introverted (E score 3/10), with Seattle, Asheville and Tucson just behind (4/10). They differ in flavor — bookish, artistic, outdoorsy — so the right one depends on your other letters, budget and climate."),
      ("Where should introverts live in the US?",
       "Introverts generally thrive where daily life is low-pressure: quiet neighborhoods, nature or libraries close by, a social culture that does not penalize disappearing for a week, and housing costs that do not force people-heavy work. The ten cities in our table all score low on extroversion and high on at least one of those."),
      ("Can introverts be happy in big cities?",
       "Yes — anonymity is an introvert superpower, and big cities supply it. The recipe is a quiet neighborhood, a short commute, and work with deep-focus time. Seattle and Boston are the classic introvert-friendly larger cities in our index."),
      ("How do I find my personal best city as an introvert?",
       "Take the free city quiz: it weights how introverted you are alongside intuition, thinking, judging, budget and climate. Your #3 matched city is free; the $9.99 report unlocks #1 and #2 with neighborhood picks.")]
    body = f"""
<p class="lede">Some cities ask you to perform. Others let you think. The most introverted cities in the USA are the second kind: places where a quiet life is not a problem to fix, where bookstores outnumber bottle-service clubs, and where nobody treats a cancelled plan as a character flaw. If you recharge alone and spend energy socially — the actual definition of introversion — the city you live in either protects your battery or bills it daily.</p>
<p>Our ranking uses the same 50-city index behind the <a href="/quiz/">MBTI City quiz</a>: every city carries an E score from 0 to 10 for how extroverted its daily culture is. The cities below score lowest — the most introverted — and we have added budget, climate and vibe so you can see what kind of quiet each one offers. Quiet comes in flavors: Portland's bookish rain, Santa Fe's desert contemplation, Burlington's lake-town calm and Anchorage's rugged self-reliance are four different lives that happen to share a low social tax.</p>
<p><a class="btn-city" href="/quiz/">Find my city — #3 free</a> <a class="btn2" href="/best-cities-for-extroverts/">Best cities for extroverts</a> <a class="btn2" href="/pricing/">Pricing</a></p>
<h2>The 10 most introverted cities in our index</h2>
{city_table(introverts)}
<p class="small">E score = how extroverted the city's daily culture is in our index (lower = more introverted). Budget, climate and vibe are the index's own tags.</p>
<h2>What makes a city introvert-friendly?</h2>
<p><b>Low social tax.</b> The defining feature is not silence; it is the absence of penalty. In introvert-friendly cities, declining invitations, leaving early and disappearing into a project for two weeks require no apology and trigger no gossip. That single cultural trait returns more energy than any park or library, because it removes the background negotiation introverts run in extroverted places.</p>
<p><b>Third places that protect focus.</b> Libraries, quiet cafés, bookstores, trails, water. Introverts think in these places, and a city that stocks them — and lets you linger without buying rounds — is supplying infrastructure, not amenities.</p>
<p><b>Anonymity or gentle familiarity.</b> Introverts do well at both ends: big-city anonymity where nobody knows your business, or small-city familiarity where the few people who know you, know you well. The painful middle is the socially demanding suburb where everyone notices and expects.</p>
<p><b>Housing that does not force people-work.</b> Rent is an introversion variable. If housing costs push you into constant client-facing, open-plan, always-on work, the city is taxing the exact resource you moved to protect. Several cities on this list — Tucson, Pittsburgh-style markets further down the index — keep costs low enough for deep-focus careers.</p>
<h2>The top introverted cities, by flavor</h2>
<h3>Portland, OR — bookish rain</h3><p>The capital of indie culture in our index, and one of its most introverted and intuitive cities. Bookstores, niche hobbies taken seriously, a rainy season that legitimizes staying in with a project. INFPs and INTPs in particular should read our <a href="/best-cities-for-infp/">best cities for INFP</a> and <a href="/best-cities-for-intp/">INTP</a> guides, where Portland ranks at or near the top.</p>
<h3>Santa Fe, NM — desert contemplation</h3><p>High-desert light, an arts economy generations deep, and a culture that treats inner life as normal adult activity. Santa Fe tops our <a href="/best-cities-for-infj/">INFJ city list</a> and suits introverts whose quiet is spiritual or artistic rather than technical.</p>
<h3>Burlington, VT — lake-town calm</h3><p>A university, a lake, mountains and progressive small-city life at a scale where you can know the interesting people without performing for a metropolis. Winters are the price; many introverts happily pay it for the enforced cozy season.</p>
<h3>Anchorage, AK — rugged self-reliance</h3><p>For introverts whose recharge is physical: wilderness at the edge of town, a competence-respecting culture and silence in industrial quantities. It tops our <a href="/best-cities-for-istp/">ISTP list</a> for exactly these reasons.</p>
<h3>Seattle, WA — the big-city option</h3><p>Coffee, rain, headphones and a tech culture where deep work is a status symbol. Seattle proves introverts do not need a small town; they need a culture that minds its own business. It ranks in the top five for <a href="/best-cities-for-intj/">INTJs</a> and INFJs alike.</p>
<h3>Asheville and Tucson — gentle and warm</h3><p>Asheville wraps introverts in Blue Ridge green and craft culture; Tucson offers desert calm, astronomers and low costs. Both suit introverts who want quiet without grey — a combination rarer than it should be.</p>
<h2>Introvert city mistakes</h2>
<ul><li><b>Confusing quiet with empty.</b> Introverts still need a few right people and interesting institutions. A beautiful void will starve the mind it was meant to rest.</li>
<li><b>Ignoring the job market.</b> Remote income makes half this list sing. Without it, check employer depth in your field before romanticizing the calm.</li>
<li><b>Skipping the winter visit.</b> Portland, Burlington, Seattle and Anchorage are different cities in February. Visit in the hard season; introverts, of all people, should choose with full information.</li></ul>
<h2>Find your introvert city by type</h2>
<p>Introversion is only one letter. INTJs need competence density, INFPs need creative oxygen, ISTJs need order, ISFJs need rooted community. Start with your type guide — <a href="/best-cities-for-intj/">INTJ</a>, <a href="/best-cities-for-intp/">INTP</a>, <a href="/best-cities-for-infj/">INFJ</a>, <a href="/best-cities-for-infp/">INFP</a>, <a href="/best-cities-for-istj/">ISTJ</a>, <a href="/best-cities-for-isfj/">ISFJ</a>, <a href="/best-cities-for-istp/">ISTP</a>, <a href="/best-cities-for-isfp/">ISFP</a> — then take the <a href="/quiz/">free quiz</a> to weight your actual answers. Your #3 city is free; <a href="/pricing/">the report</a> unlocks #1 and #2. Not sure of your type? The <a href="/mbti-test/">free 60-question test</a> takes five minutes. Comparing with an extroverted partner or friend? Read <a href="/introvert-vs-extrovert-cities/">introvert vs extrovert cities</a> and plan the move with our <a href="/mbti-relocation-guide/">relocation guide</a>.</p>
{EMAIL_FORM.format(source="most-introverted-cities")}
<h2>FAQ</h2>{faq_html(faq)}"""
    page("/most-introverted-cities-usa/",
         "Most Introverted Cities in the USA — Top 10 Quiet Places to Live",
         "The most introverted cities in the USA, ranked from our 50-city index: Portland, Santa Fe, Burlington, Anchorage, Seattle and more — with budget, climate and vibe.",
         body, extra=faq_schema(faq),
         hero=("City Guide · Introverts", "Most Introverted Cities <em>in the USA</em>",
               "Where a quiet life is not a problem to fix — ranked by our 50-city index. Your #3 personal match is free."))

    # ---- best cities for extroverts ----
    faq = [
      ("What is the best city for extroverts in the USA?",
       "New York City, Miami and Las Vegas tie at the top of our index (E score 10/10), followed by Austin, Los Angeles and Nashville (9/10). New York offers scale, Miami offers warmth and expressiveness, Las Vegas offers a 24-hour action economy, and Nashville offers the friendliest gathering culture."),
      ("Where should extroverts live?",
       "Extroverts thrive where people gather easily and often: dense neighborhoods, festivals, sports, nightlife, open social scenes and people-facing work. The ten cities in our table score highest on extroverted daily culture, across very different climates and budgets."),
      ("Can extroverts be happy in smaller cities?",
       "Yes, if the smaller city has gathering density — a university, a music scene, tourism or strong civic life. Nashville and New Orleans punch far above their size for extroverts because people are out, together, constantly."),
      ("How do I find my personal best city as an extrovert?",
       "Take the free city quiz: it weights how extroverted you are alongside your other letters, budget and climate. Your #3 matched city is free; the $9.99 report unlocks #1 and #2 with neighborhood picks.")]
    body = f"""
<p class="lede">Extroverts do not just like people; they run on them. The best cities for extroverts are places where gathering is the default setting — where strangers talk, scenes welcome newcomers, the calendar fills itself and your energy is treated as an asset instead of a volume problem. In the wrong city, an extrovert does not become calm. They become flat, then restless, then convinced something is wrong with them. Usually nothing is wrong with them. The city is just undersupplying the resource they metabolize.</p>
<p>Our ranking uses the same 50-city index behind the <a href="/quiz/">MBTI City quiz</a>: each city carries an E score from 0 to 10 for how extroverted its daily culture is. The ten cities below score highest. Notice they are not all the same kind of loud — New York's density, Miami's expressiveness, Las Vegas's action economy, Austin's festival circuit and Nashville's warm gathering culture are five different fuels. Picking the right flavor matters as much as picking a high score.</p>
<p><a class="btn-city" href="/quiz/">Find my city — #3 free</a> <a class="btn2" href="/most-introverted-cities-usa/">Most introverted cities</a> <a class="btn2" href="/pricing/">Pricing</a></p>
<h2>The 10 best cities for extroverts in our index</h2>
{city_table(extroverts)}
<p class="small">E score = how extroverted the city's daily culture is in our index (higher = more extroverted). Budget, climate and vibe are the index's own tags.</p>
<h2>What extroverts actually need from a city</h2>
<p><b>Gathering density.</b> Not just population — occasions. Festivals, sports, nightlife, markets, patios, scenes. Extroverts recharge in the presence of people, so a city where people are out, together, often, is supplying infrastructure. A giant city where social life hides in private apartments can starve an extrovert more than a small festival town.</p>
<p><b>Open doors.</b> Some cities are dense but closed: social circles formed in school, newcomers kept at arm's length for years. Extroverts need low-barrier scenes — meetups, teams, venues and neighborhoods where showing up twice makes you a regular. Austin, Nashville and New Orleans are famous for this; it is a cultural trait, not a size trait.</p>
<p><b>People-facing opportunity.</b> Sales, hospitality, media, events, coaching, founding — extroverts monetize energy and connection. The best extrovert cities pair social life with industries that pay for exactly that, so the gift compounds instead of only costing.</p>
<p><b>Appreciation for volume.</b> In the right city, enthusiasm reads as leadership and warmth. In the wrong one, the same person is told to tone it down in every room. That daily friction is the thing extroverts are actually moving away from, even when they describe it as boredom.</p>
<h2>The top extrovert cities, by flavor</h2>
<h3>New York City, NY — maximum density</h3><p>The largest supply of people, scenes, stages and rooms to work on the continent, in a culture that respects directness and results. It tops our <a href="/best-cities-for-entj/">ENTJ</a> and <a href="/best-cities-for-enfj/">ENFJ</a> lists. The entry fee is cost and competition; extroverts with a clear edge thrive, vague ambition pays full price.</p>
<h3>Miami, FL — warmth at full volume</h3><p>International, expressive, celebration-forward, with gathering culture outdoors year-round. Miami tops our <a href="/best-cities-for-esfp/">ESFP list</a> and ranks near the top for ESTPs and ENFPs. Anchor in one genuine community so the energy compounds.</p>
<h3>Las Vegas, NV — the action economy</h3><p>A 24-hour city built on hosting, risk, showmanship and reading people. It tops our <a href="/best-cities-for-estp/">ESTP list</a>. Extroverts who install brakes — money rules, sleep, one steady community — keep the upside.</p>
<h3>Austin, TX — the festival circuit</h3><p>Live music as civic religion, startups and comedy, and a social contract that says yes quickly. Austin ranks near the top for <a href="/best-cities-for-enfp/">ENFPs</a> and ENTPs: extroverted and intuitive at a scale where you can know the scene.</p>
<h3>Los Angeles and Nashville — stage and table</h3><p>Los Angeles offers extroverts scale: every scene and audience exists, under sunshine. Nashville offers the warmest gathering culture on the list — music, hospitality and tables that fill fast — and ranks at the top for ENFJs. Choose stage or table; both are extrovert fuel, differently flavored.</p>
<h3>Chicago, New Orleans, Atlanta, San Diego, Dallas, Memphis</h3><p>The 8/10 tier is where value lives: Chicago's big-city depth without coastal prices, New Orleans's soulful spontaneity (our top ENFP city), Atlanta's booming social economy, San Diego's outdoor physical scene, Dallas's business energy and Memphis's authentic music culture at low cost.</p>
<h2>Extrovert city mistakes</h2>
<ul><li><b>Choosing the quiet, sensible city</b> for a partner or a spreadsheet, then going flat and calling it maturity. It is not maturity; it is under-fueling.</li>
<li><b>Confusing crowds with community.</b> Extroverts need recurring people who know and appreciate them, not just anonymous density. Check for scenes, not just venues.</li>
<li><b>Ignoring the money system.</b> Celebration cities are expensive. Automatic savings before the fun starts is the difference between an extrovert life and an extrovert debt.</li></ul>
<h2>Find your extrovert city by type</h2>
<p>Extroversion is one letter of four. ENTJs need decision velocity, ENFPs need creative collisions, ESFJs need a table, ESTPs need a scoreboard. Start with your type guide — <a href="/best-cities-for-entj/">ENTJ</a>, <a href="/best-cities-for-entp/">ENTP</a>, <a href="/best-cities-for-enfj/">ENFJ</a>, <a href="/best-cities-for-enfp/">ENFP</a>, <a href="/best-cities-for-estj/">ESTJ</a>, <a href="/best-cities-for-esfj/">ESFJ</a>, <a href="/best-cities-for-estp/">ESTP</a>, <a href="/best-cities-for-esfp/">ESFP</a> — then take the <a href="/quiz/">free quiz</a> to weight your actual answers. Your #3 city is free; <a href="/pricing/">the report</a> unlocks #1 and #2. Moving with an introvert? Read <a href="/introvert-vs-extrovert-cities/">introvert vs extrovert cities</a> before you pick, and plan with our <a href="/mbti-relocation-guide/">relocation guide</a>.</p>
{EMAIL_FORM.format(source="best-cities-extroverts")}
<h2>FAQ</h2>{faq_html(faq)}"""
    page("/best-cities-for-extroverts/",
         "Best Cities for Extroverts — Top 10 Social Places to Live in the USA",
         "The best cities for extroverts, ranked from our 50-city index: New York, Miami, Las Vegas, Austin, Los Angeles, Nashville and more — with budget, climate and vibe.",
         body, extra=faq_schema(faq),
         hero=("City Guide · Extroverts", "Best Cities for <em>Extroverts</em>",
               "Where gathering is the default setting — ranked by our 50-city index. Your #3 personal match is free."))

    # ---- introvert vs extrovert cities ----
    faq = [
      ("What is the difference between introvert and extrovert cities?",
       "Introvert cities have a low social tax: quiet third places, nature or libraries nearby, and a culture that does not penalize disappearing for a week. Extrovert cities have gathering density: scenes, festivals and open social doors where people are out together often. Our index scores this as an E score from 0 to 10 per city."),
      ("Can an introvert and extrovert couple agree on a city?",
       "Yes — the winning formula is usually a mid-E city, or a high-energy city with a quiet neighborhood (or the reverse). Cities like Denver, San Diego, Nashville and Charlotte sit near the middle of our index and let each partner dose social life differently within the same home base."),
      ("What if I am an ambivert?",
       "Most people are somewhere in the middle, and strength matters more than the letter. That is why the quiz weights how strongly you lean, not just which side. Ambiverts often do best in mid-E cities with both scenes and quiet infrastructure — and should weight climate, budget and work more heavily."),
      ("Does introversion mean I should avoid big cities?",
       "No. Anonymity is introvert-friendly, and Seattle, Boston and even New York neighborhoods work well for introverts with a quiet home base and deep-focus work. What drains introverts is social obligation density, not population density.")]
    mid = sorted(CITIES, key=lambda c: (abs(c["E"] - 6), c["name"]))[:8]
    body = f"""
<p class="lede">Introvert cities and extrovert cities are not good and bad versions of the same place. They are different energy economies. One protects the battery; the other charges it in public. Choosing between them is not about which is more fun — it is about which one your nervous system can afford, every ordinary Tuesday, for years. This guide explains the difference, shows where our 50-city index draws the line, and helps mixed couples, ambiverts and the genuinely unsure pick a city that does not require a personality transplant.</p>
<p><a class="btn-city" href="/quiz/">Take the free city quiz</a> <a class="btn2" href="/most-introverted-cities-usa/">Most introverted cities</a> <a class="btn2" href="/best-cities-for-extroverts/">Best cities for extroverts</a></p>
<h2>The core difference: social tax vs gathering density</h2>
<p>Every city in our index carries an E score from 0 to 10 for how extroverted its daily culture is. At the low end — Portland, Santa Fe, Burlington and Anchorage at 3/10 — the defining trait is a <b>low social tax</b>: declining invitations, leaving early and vanishing into a project carry no penalty, and third places like libraries, trails and quiet cafés protect focus. At the high end — New York, Miami and Las Vegas at 10/10 — the defining trait is <b>gathering density</b>: scenes, festivals, nightlife and open social doors mean people are out together constantly, and showing up twice makes you a regular.</p>
<p>Neither is a compliment or an insult. An introvert in a 10/10 city spends the week recovering from the weekend. An extrovert in a 3/10 city spends the week manufacturing stimulation and being told, gently, to calm down. Both end up blaming themselves for what is actually an energy-economy mismatch. The fix is rarely willpower. It is geography.</p>
<h2>Introvert cities vs extrovert cities, side by side</h2>
<div class="chartwrap"><table>
<tr><th>Dimension</th><th>Introvert cities (E 3–4)</th><th>Extrovert cities (E 8–10)</th></tr>
<tr><td>Social default</td><td>Opt-in; disappearing is normal</td><td>Opt-out; gathering is the default</td></tr>
<tr><td>Third places</td><td>Libraries, trails, quiet cafés, bookstores</td><td>Venues, festivals, patios, scenes</td></tr>
<tr><td>Friendship style</td><td>Few, deep, slow-forming</td><td>Wide, fast, activity-based</td></tr>
<tr><td>Work culture fit</td><td>Deep focus, remote, research, craft</td><td>People-facing, sales, hosting, founding</td></tr>
<tr><td>Weekend shape</td><td>Restorative, planned, small</td><td>Spontaneous, social, full</td></tr>
<tr><td>Typical cost trap</td><td>Cheap rent, thin job market</td><td>Great scenes, expensive everything</td></tr>
<tr><td>Examples in our index</td><td>Portland, Santa Fe, Burlington, Seattle, Asheville</td><td>New York, Miami, Las Vegas, Austin, Nashville</td></tr>
</table></div>
<h2>The middle cities: where mixed pairs land</h2>
<p>Most real households are mixed. An introvert and an extrovert choosing a city together should not average their preferences into a place neither loves; they should look for <b>dose control</b> — a city where social life is available on tap but never mandatory, and quiet is available without exile. In our index that is the E 6–7 band:</p>
{city_table(mid)}
<p>Denver pairs an outdoorsy social scene with neighborhood quiet. San Diego lets the extrovert live outside with people while the introvert recharges by the same ocean, alone. Nashville gathers warmly without big-city harshness. Charlotte and Richmond offer community and calm in one package. The neighborhood choice then does the fine-tuning: live near the scene for the extrovert's weeknights, or one neighborhood removed for the introvert's sleep — a fifteen-minute difference that decides whether the compromise actually works.</p>
<h2>Ambiverts and the strength question</h2>
<p>Introversion and extroversion are sliders, not switches. A mild introvert (E 45%) in a 7/10 city with a quiet home may be perfectly fueled, while a strong extrovert in the same city feels understimulated. This is exactly why our <a href="/quiz/">quiz</a> weights how strongly you answer, not just which letter you claim — and why your #3 free city can surprise you. If you do not know your type or your strength, the free <a href="/mbti-test/">60-question test</a> reports dimension percentages, which are more useful for city choice than the four letters alone.</p>
<h2>How to test a city before you move</h2>
<ul>
<li><b>Visit on ordinary days.</b> A festival weekend lies to both types. Spend a Tuesday and a Wednesday living the actual routine: commute, groceries, work hours, evening.</li>
<li><b>Count recovery.</b> Introverts: after a social day there, how long until you feel like yourself? Extroverts: after a quiet day there, are you restored or climbing the walls? The answer is the data.</li>
<li><b>Check the third places.</b> Introverts, find your library, trail and quiet café. Extroverts, find your scene and show up twice — did anyone learn your name?</li>
<li><b>Price the whole life.</b> Rent that forces people-heavy work taxes introverts; rent that eats the social budget taxes extroverts. Run both numbers.</li>
</ul>
<h2>A note on seasons and life stages</h2>
<p>The right answer can change with life stage, and that is not inconsistency — it is the same wiring in a different season. A strong extrovert may love a 10/10 city at twenty-five and choose a 7/10 city with a garden and a table of old friends at forty, without becoming an introvert. A strong introvert may spend a decade in a big anonymous city building a career, then cash that anonymity in for a quiet town where the few people know them well. When you run the quiz, answer for the life you are actually entering — the next three to five years, with its work, family and energy reality — not the life you had at your most social or most solitary. Cities are long commitments with expensive exits; matching the season you are in beats matching an idealized version of your type.</p>
<h2>Choose by type, then by answers</h2>
<p>Your other three letters refine everything: an INTJ and an ISFJ are both introverts who need almost opposite cities, and an ENFP and an ESTJ are both extroverts who would bore each other in the wrong place. Start with your <a href="/mbti-types/">type guide</a> and its city list — for example <a href="/best-cities-for-intj/">INTJ</a>, <a href="/best-cities-for-infp/">INFP</a>, <a href="/best-cities-for-enfp/">ENFP</a> or <a href="/best-cities-for-estp/">ESTP</a> — then take the <a href="/quiz/">free quiz</a> so your budget, climate and strength of preference get their vote. Your #3 city is free; the <a href="/pricing/">$9.99 report</a> unlocks #1 and #2 with neighborhood picks and a relocation plan. Planning the actual move? Our <a href="/mbti-relocation-guide/">MBTI relocation guide</a> covers the timeline.</p>
{EMAIL_FORM.format(source="introvert-vs-extrovert")}
<h2>FAQ</h2>{faq_html(faq)}"""
    page("/introvert-vs-extrovert-cities/",
         "Introvert vs Extrovert Cities — How to Choose Where to Live",
         "Introvert vs extrovert cities explained: social tax vs gathering density, the middle cities for mixed couples and ambiverts, and how to test a city before moving.",
         body, extra=faq_schema(faq),
         hero=("City Guide · Compare", "Introvert vs Extrovert <em>Cities</em>",
               "Two energy economies, one decision — with the middle cities where mixed pairs actually land."))

    # ---- relocation guide ----
    faq = [
      ("How do I choose a city based on my MBTI type?",
       "Start with your type's city shortlist to see where your wiring concentrates, then weight the practical constraints: budget, climate, job depth and how strongly you lean on each dimension. Our free quiz does that weighting from your answers — your #3 city is free, and the $9.99 report unlocks #1 and #2 with neighborhood picks and a step-by-step plan."),
      ("How long should I visit a city before moving there?",
       "At least one long weekend that includes ordinary weekdays, ideally in the city's hardest season. Live the routine — commute, groceries, work hours, evening — rather than the highlight reel. If you can, rent in your target neighborhood for two to four weeks before signing a year lease."),
      ("Should I move for a job or choose the city first?",
       "If your field is concentrated (finance, film, policy), the job market chooses the shortlist and personality picks within it. If your work is remote or portable, choose the city for fit and let income follow — but secure the income before the lease, not after."),
      ("What does the $9.99 report include?",
       "Your #1 and #2 matched cities in full (your #3 is the free preview), neighborhood picks for each city, and a step-by-step relocation plan. One-time payment, no subscription. See the pricing page for the free vs paid comparison.")]
    type_links = " · ".join(f"<a href='/best-cities-for-{c.lower()}/'>{c}</a>" for c in CODES)
    body = f"""
<p class="lede">Moving cities is the largest lifestyle decision most people make, and most make it with the least structured thinking: a job offer, a partner, a vibe from a long weekend. An MBTI relocation guide cannot choose for you — but it can stop you from choosing a city that fights your wiring every day for years. This guide combines the personality layer (which cities fit your type) with the practical layer (budget, work, neighborhood, timing) into one sequence you can actually run.</p>
<p><a class="btn-city" href="/quiz/">Start with the free quiz — #3 city free</a> <a class="btn2" href="/pricing/">See pricing</a> <a class="btn2" href="/mbti-test/">Free MBTI test</a></p>
<h2>Step 1: Know your wiring, and its strength</h2>
<p>Four letters are a headline; the percentages are the article. A mild introvert and a strong introvert need different cities, and the same is true for intuition, thinking and judging. If you do not know your type, take the free <a href="/mbti-test/">60-question test</a> and note the dimension percentages, not just the code. Then read your type's city shortlist — {type_links} — to see where your wiring concentrates in our 50-city index, and why.</p>
<h2>Step 2: Let the quiz weight your answers</h2>
<p>Type lists rank for the average member of your type. You are not average: you have a budget, a climate tolerance, a pace preference and a strength of lean on every dimension. The <a href="/quiz/">city match quiz</a> asks 28 questions and ranks all 50 cities against your answers. Your #3 matched city and its overview are free, no account and no card. If the result surprises you, that is information — check which answers drove it before dismissing it. The full report ($9.99 one-time, no subscription) unlocks your #1 and #2 cities in full, neighborhood picks and the step-by-step relocation plan; <a href="/pricing/">pricing</a> shows exactly what is free vs paid.</p>
<h2>Step 3: Run the practical filters</h2>
<p><b>Budget.</b> Price the whole life, not the rent: housing, car or transit, taxes, healthcare, flights home. A city that forces work fighting your wiring — people-heavy work for a strong introvert, solitary processing for a strong extrovert — is more expensive than its rent suggests. For the arithmetic, <a href="https://citycost.app/">CityCost compares equivalent salary and rent city by city</a> — run your shortlist through it before the neighborhood visits, not after.</p>
<p><b>Work depth.</b> Check employer depth in your actual field, not the city's general reputation. Talk to two people doing your job there. If you are remote, confirm the income is portable and durable before the lease, and check time-zone overlap with your team.</p>
<p><b>Climate honesty.</b> Visit in the hardest season. Portland in February, Phoenix in August, Minneapolis in January, Miami in September — the hard month is the city you are actually buying. Introverts and extroverts both lie to themselves about climate; the visit corrects it.</p>
<p><b>Social economy.</b> Read <a href="/introvert-vs-extrovert-cities/">introvert vs extrovert cities</a> and check the E score of your candidates. Mixed household? Aim for dose control: scenes on tap, quiet on demand, and a neighborhood choice that fine-tunes both.</p>
<h2>Step 4: Test the neighborhood, not just the city</h2>
<p>People do not live in cities; they live in neighborhoods, and the variance inside one metro is larger than the variance between metros. Shortlist two or three neighborhoods you can actually afford. Walk them morning, evening and weekend. Buy groceries, ride the commute, find your third place — library, trail, café, gym, scene — and notice whether daily life feels like relief or effort. That signal, especially for strongly-typed people, is usually right. If possible, rent short-term in the target neighborhood for two to four weeks before a year lease; it is the cheapest insurance in the whole move.</p>
<h2>Step 5: The 90-60-30 timeline</h2>
<ul>
<li><b>90 days out:</b> shortlist locked (quiz result plus type list), budget run, job or remote income confirmed, hardest-season visit done or booked.</li>
<li><b>60 days out:</b> neighborhood chosen, housing search active, lease terms and move logistics priced, community anchors identified — one group, team, congregation or scene to join in week one.</li>
<li><b>30 days out:</b> lease signed or short-term rental booked, utilities and address changes queued, goodbyes planned properly rather than squeezed.</li>
<li><b>First month there:</b> join the anchor community immediately, establish the third place, keep one familiar ritual from the old life. Personality fit gets you to the right city; routines make it home.</li>
</ul>
<h2>Relocation mistakes by temperament</h2>
<p><b>Analysts (INTJ, INTP, ENTJ, ENTP)</b> over-optimize the spreadsheet and underweight social texture and climate, then wonder why the correct city feels wrong. <b>Diplomats (INFJ, INFP, ENFJ, ENFP)</b> move for meaning or people and under-run the budget, letting rent force misaligned work. <b>Sentinels (ISTJ, ISFJ, ESTJ, ESFJ)</b> root deeply in a place chosen for a job alone, without checking whether the community deserves the roots. <b>Explorers (ISTP, ISFP, ESTP, ESFP)</b> choose the exciting city and skip the boring systems — savings, lease math, income durability — that keep excitement sustainable. Knowing your family's failure mode is half the guide.</p>
<h2>After you move: the first 90 days</h2>
<p>Personality fit is a hypothesis until you have lived ordinary weeks in the place. Give the city ninety days of real routine before judging it: the commute in bad weather, the grocery run, the work rhythm, the evenings. Most relocation regret in the first month is grief for the old life wearing the new city's clothes, and it fades as anchors form — the regular café, the team, the neighbor whose name you know. Judge at day ninety by energy, not excitement: do ordinary Tuesdays leave you with more of yourself than they used to? If yes, the wiring match is real. If a specific friction persists — social tax, cost pressure, climate, work depth — name it precisely, because each has a different fix, from a neighborhood change to a job change to, occasionally, admitting the city itself was wrong and using what you learned in the next choice. Data, not shame.</p>
<p>Want a second opinion that owes nothing to personality theory? Our sister quiz, the <a href="https://realzodiactest.com/zodiac-city-match/">Cosmic City Match</a>, ranks cities by your zodiac sign plus lifestyle answers — your #3 there is free, too. If both quizzes keep naming the same city, that is worth taking seriously.</p>
<h2>Free vs paid: what you get</h2>
<p>Free: the <a href="/mbti-test/">MBTI test</a>, all 16 type guides, compatibility tools, every city guide on this site, and your #3 matched city from the <a href="/quiz/">quiz</a>. Paid ($9.99 one-time): your #1 and #2 cities in full, neighborhood picks and the step-by-step relocation plan. No subscription, no auto-renewal. The <a href="/pricing/">pricing page</a> has the full comparison table, and our <a href="/methodology/">methodology</a> explains how the matching works.</p>
{EMAIL_FORM.format(source="relocation-guide")}
<h2>FAQ</h2>{faq_html(faq)}
<p class="small">More guides: <a href="/most-introverted-cities-usa/">most introverted cities</a> · <a href="/best-cities-for-extroverts/">best cities for extroverts</a> · <a href="/introvert-vs-extrovert-cities/">introvert vs extrovert cities</a> · <a href="/mbti-types/">all 16 types</a> · <a href="/compatibility/">compatibility</a></p>"""
    page("/mbti-relocation-guide/",
         "MBTI Relocation Guide — Choose a City That Fits Your Personality",
         "The MBTI relocation guide: know your wiring, weight your answers with the free quiz, run budget, work and climate filters, test neighborhoods, and follow the 90-60-30 timeline.",
         body, extra=faq_schema(faq),
         hero=("Relocation Guide", "MBTI <em>Relocation Guide</em>",
               "Choose a city that fits your wiring — then run the practical filters before you sign anything."))
