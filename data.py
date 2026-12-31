# 16 types: code, nickname(own), group, color, tagline, traits, strengths, growth, love, friendship, career, city vibe, characters(fictional archetypes), quote
TYPES = [
("INTJ","The Quiet Architect","Analysts","#5b5bd6","You see the system behind everything — and you are already three moves ahead.",
 "Strategic, independent and relentlessly logical, INTJs turn long-term visions into working plans. They trust competence over consensus and would rather be right alone than popular and wrong.",
 ["Long-range strategic thinking","Fierce independence","Calm under pressure","High standards, quietly kept"],
 "Let people in before the plan is perfect. INTJs grow when they share half-formed ideas and discover that collaboration does not always slow them down.",
 "INTJs love like they plan: deliberately. They show devotion through problem-solving, loyalty and building a future together, not grand gestures. They need a partner who respects alone time and engages their mind.",
 "Few but deep. INTJs keep a small circle of people who can keep up intellectually and do not demand constant social maintenance.",
 ["Systems architect","Research scientist","Strategy consultant","Software engineer","Investor"],
 "A city with libraries, serious coffee and room to think — think Austin outskirts, Denver or Chicago's quieter neighborhoods.",
 ["The mastermind strategist","The lone inventor","The chess-playing antihero"],
 "I am not cold. I am just running a simulation of this conversation."),
("INTP","The Curious Tinkerer","Analysts","#7c6bd9","Your brain is a browser with 47 tabs open — and every tab is interesting.",
 "INTPs live to understand how things work. Theoretical, original and allergic to dogma, they chase ideas wherever they lead and lose track of everything else.",
 ["Original, analytical mind","Open to any idea with evidence","Playful intellectual honesty","Deep focus on fascinations"],
 "Finish one thing before starting five. INTPs grow when they ship imperfect work and let the world react to it.",
 "INTPs fall for minds first. They express love by sharing their weirdest thoughts and fixing your problems at 2 a.m. They need patience, space and zero mind-reading expectations.",
 "Low-maintenance and loyal. INTPs may vanish into a rabbit hole for weeks, then reappear with a fascinating fact and total devotion.",
 ["Programmer","Data scientist","Philosopher-academic","Game designer","Inventor"],
 "A quirky, affordable city with bookstores and makerspaces — Portland, Pittsburgh or Madison energy.",
 ["The absent-minded professor","The mad scientist with a heart","The hacker who saves the day"],
 "I had a thought. Then the thought had thoughts."),
("ENTJ","The Bold Commander","Analysts","#4a4ae0","You do not wait for permission. You build the road and charge down it.",
 "ENTJs are natural-born organizers of people and projects. Decisive, driven and charismatic, they see inefficiency as a personal insult.",
 ["Decisive leadership","Relentless drive","Strategic big-picture vision","Confidence that rallies teams"],
 "Slow down for feelings — yours and other people's. ENTJs grow when they listen before they optimize.",
 "ENTJs pursue love like a goal: directly and wholeheartedly. They build power-couple dynamics and need a partner who is a true equal, not a follower.",
 "ENTJs collect capable, ambitious friends and turn hangouts into mastermind sessions. Loyalty is absolute once earned.",
 ["Founder / CEO","Operations director","Lawyer","Management consultant","Producer"],
 "A high-energy hub where ambition is the local language — New York, Chicago or Dallas.",
 ["The empire builder","The battlefield general","The boardroom shark"],
 "We can do this the efficient way, or we can do it your way twice."),
("ENTP","The Sparkling Debater","Analysts","#8a5cf6","Every rule you meet is just a suggestion waiting for a better idea.",
 "ENTPs are idea machines: quick-witted, curious and bored by routine. They argue for sport, pivot for fun and charm their way out of anything.",
 ["Lightning-fast wit","Endless idea generation","Charisma and adaptability","Sees every angle of a problem"],
 "Commitment is not a cage. ENTPs grow when they follow one idea past the exciting part into the finishing part.",
 "ENTPs flirt through debate and fall for sparring partners. They need novelty, banter and a partner who is not threatened by their restless mind.",
 "The friend who knows everyone and starts the group chat chaos. ENTPs bond through ideas, jokes and shared schemes.",
 ["Entrepreneur","Creative director","Marketer","Inventor","Broadcaster"],
 "A city that never sits still — Los Angeles, Miami or Austin's festival circuit.",
 ["The trickster mentor","The court jester with a plan","The startup founder in every movie"],
 "I am not arguing. I am stress-testing your opinion."),
("INFJ","The Gentle Visionary","Diplomats","#2e9e7b","You feel what people need before they can say it — and you quietly fix it.",
 "INFJs combine deep empathy with a private, determined vision of how the world should be. Rare, insightful and quietly stubborn about their values.",
 ["Profound empathy and insight","Quiet determination","Creative, symbolic thinking","Loyalty that runs deep"],
 "Say what you need before resentment builds. INFJs grow when they let others carry some of the emotional weight.",
 "INFJs seek soul-level connection and love with total devotion. They need honesty, depth and a partner who notices their inner world without being told.",
 "INFJs are the friend everyone confides in. Their circle is small, sacred and fiercely protected.",
 ["Counselor","Writer","UX researcher","Nonprofit leader","Teacher"],
 "A soulful city with nature nearby — Santa Fe, Asheville or Portland.",
 ["The wise guide","The quiet prophet","The healer with a secret mission"],
 "I understood you three sentences ago. I am just waiting for you to catch up."),
("INFP","The Dreaming Poet","Diplomats","#3cb371","Your inner world is a whole universe — tender, vivid and uncompromising.",
 "INFPs are idealists guided by inner values. Creative, empathetic and quietly rebellious, they search for meaning in everything they touch.",
 ["Deep empathy and imagination","Strong personal values","Creative expression","Open-minded acceptance"],
 "Turn dreams into deadlines. INFPs grow when they act before they feel ready and let reality edit the fantasy.",
 "INFPs love romantically and completely, seeing the best in their partner. They need authenticity, gentleness and room to dream out loud.",
 "Warm, accepting and endlessly supportive — INFPs are the friend who writes you a poem when life gets hard.",
 ["Writer / poet","Illustrator","Therapist","Musician","Social worker"],
 "An artsy, gentle city — Asheville, Tucson or New Orleans' quieter corners.",
 ["The wandering storyteller","The gentle rebel","The dreamer who changes hearts"],
 "Reality is fine. I just prefer the version with more meaning."),
("ENFJ","The Warm Mentor","Diplomats","#1f9d8a","You walk into a room and somehow everyone leaves believing in themselves.",
 "ENFJs are charismatic helpers who organize people around a shared good. Empathetic, expressive and driven to lift others up.",
 ["Natural mentorship","Emotional intelligence","Organizing people with heart","Infectious optimism"],
 "Your needs count too. ENFJs grow when they rest without guilt and let others lead sometimes.",
 "ENFJs love generously and attentively, remembering every detail. They need appreciation, reciprocity and a partner who shows up emotionally.",
 "The glue of every friend group. ENFJs plan the trips, remember the birthdays and mediate the drama.",
 ["Teacher","Coach","HR leader","Community organizer","Therapist"],
 "A warm, connected city — Nashville, Charlotte or San Diego.",
 ["The beloved teacher","The team captain with a heart","The community builder"],
 "I already made a plan for your growth. You are welcome."),
("ENFP","The Free-Spirited Spark","Diplomats","#22b573","Life is a festival and you are somehow both the guest and the fireworks.",
 "ENFPs are enthusiastic explorers of people and possibilities. Warm, imaginative and spontaneous, they find magic in ordinary days.",
 ["Boundless enthusiasm","People-reading superpower","Creative idea flow","Authentic, joyful energy"],
 "Finish the project, then chase the next spark. ENFPs grow with gentle structure that protects their freedom.",
 "ENFPs fall fast and love loudly, showering partners with affection and adventure. They need freedom, appreciation and someone who keeps up.",
 "Everyone's favorite plus-one. ENFPs turn strangers into friends and Tuesdays into stories.",
 ["Creative producer","Journalist","Entrepreneur","Performer","Brand storyteller"],
 "A sunny, social, creative city — Los Angeles, Austin or Miami.",
 ["The joyful sidekick who steals the film","The wandering muse","The friend-group sunshine"],
 "I have twelve plans for today and I love all of them."),
("ISTJ","The Steady Guardian","Sentinels","#3a7bd5","You are the person everyone trusts when it actually matters.",
 "ISTJs are responsible, factual and quietly dependable. They honor commitments, respect proven methods and keep the world running.",
 ["Unshakeable reliability","Attention to detail","Calm, practical judgment","Loyalty and integrity"],
 "Change is not always a threat. ISTJs grow when they experiment in small, safe doses.",
 "ISTJs show love through consistency: showing up, providing, remembering. They need stability, honesty and appreciation for their steady care.",
 "Loyal for decades. ISTJs may not text daily, but they will help you move house without being asked twice.",
 ["Accountant","Operations manager","Engineer","Auditor","Logistics lead"],
 "An orderly, affordable city with strong community — Columbus, Kansas City or Raleigh.",
 ["The incorruptible officer","The keeper of traditions","The rock of the team"],
 "It is handled. It was handled yesterday, actually."),
("ISFJ","The Kind Protector","Sentinels","#4a90d9","You remember how everyone takes their coffee — and what they are quietly going through.",
 "ISFJs are warm, meticulous caretakers. They notice details others miss and express love through thoughtful, practical acts.",
 ["Thoughtful attentiveness","Steady, gentle reliability","Excellent memory for people","Quiet generosity"],
 "Ask for help before you are empty. ISFJs grow when they set boundaries without apologizing for them.",
 "ISFJs love devotedly and practically, creating a warm home and remembering every preference. They need gratitude and emotional safety.",
 "The friend who checks in, brings soup and remembers anniversaries. ISFJ friendship is a safe harbor.",
 ["Nurse","Teacher","Social worker","Office manager","Librarian"],
 "A friendly, rooted city — Minneapolis, Pittsburgh or Richmond.",
 ["The devoted caretaker","The quiet hero behind the scenes","The keeper of everyone's stories"],
 "I made extra. I always make extra, just in case you need some."),
("ESTJ","The Organized Leader","Sentinels","#2f6fd0","Chaos walks in, you hand it a checklist, and suddenly it behaves.",
 "ESTJs are decisive organizers who value order, tradition and getting things done right. They lead from the front and expect the same effort they give.",
 ["Clear, decisive leadership","Organizational mastery","Strong work ethic","Direct, honest communication"],
 "Not every problem needs a rule. ESTJs grow when they make room for feelings and flexible approaches.",
 "ESTJs build stable, committed partnerships and show love by providing and protecting. They need respect, clarity and shared goals.",
 "ESTJs organize the reunion, book the venue and keep the group on schedule. Dependable to the core.",
 ["Operations director","Project manager","Judge / lawyer","Business owner","Administrator"],
 "A structured, opportunity-rich city — Dallas, Charlotte or Indianapolis.",
 ["The no-nonsense mayor","The drill-sergeant with a soft spot","The family patriarch/matriarch"],
 "There is a right way to do this. Let me show you."),
("ESFJ","The Caring Host","Sentinels","#5b9bd5","Your superpower is making everyone feel like they belong at the table.",
 "ESFJs are warm, social organizers who thrive on harmony and community. They remember birthdays, host gatherings and keep traditions alive.",
 ["Warm hospitality","Social organizing talent","Practical helpfulness","Loyalty to community"],
 "You cannot please everyone — and that is okay. ESFJs grow when they tolerate a little disharmony.",
 "ESFJs love attentively and expressively, building cozy shared rituals. They need appreciation, reassurance and togetherness.",
 "The heart of the friend group. ESFJs plan, host, check in and make sure nobody is left out.",
 ["Event planner","Teacher","Healthcare coordinator","HR specialist","Realtor"],
 "A sociable, family-friendly city — Nashville, Atlanta or Phoenix suburbs.",
 ["The beloved host","The neighborhood glue","The tradition keeper"],
 "Everyone is fed, everyone is happy. My work here is done."),
("ISTP","The Cool Craftsman","Explorers","#e08a2e","Give you a broken machine and ten quiet minutes — it will work better than before.",
 "ISTPs are hands-on problem solvers who stay calm in a crisis. Curious about how things work, allergic to drama, masters of the practical fix.",
 ["Mechanical / technical genius","Crisis calm","Adaptable improvisation","Independent self-reliance"],
 "Say it before it becomes a problem. ISTPs grow when they communicate needs instead of silently withdrawing.",
 "ISTPs show love by doing: fixing, building, showing up in emergencies. They need space, trust and zero clinginess.",
 "Low-key, loyal and fun in a crisis. ISTP friends bond over shared activities, not heart-to-hearts.",
 ["Mechanic / technician","Pilot","Forensic analyst","Software developer","Athlete"],
 "A city with garages, trails and room to tinker — Denver, Boise or Salt Lake City.",
 ["The silent action hero","The master mechanic","The lone-wolf troubleshooter"],
 "Hold my coffee. I have got this."),
("ISFP","The Gentle Artist","Explorers","#e8a13a","You experience life in color, texture and feeling — and you make it beautiful.",
 "ISFPs are sensitive, spontaneous creators who live in the present moment. They express themselves through art, style and quiet kindness.",
 ["Aesthetic sensitivity","Gentle, non-judgmental warmth","Spontaneous adaptability","Authentic self-expression"],
 "Plan just enough to protect your freedom. ISFPs grow when they finish and share their creations.",
 "ISFPs love softly and sensorially — small gestures, shared experiences, quiet presence. They need acceptance and freedom to be themselves.",
 "Easygoing and kind, ISFPs are the friend who drags you to a sunset picnic and makes it unforgettable.",
 ["Designer","Photographer","Chef","Veterinarian","Musician"],
 "A beautiful, laid-back city — San Diego, Santa Fe or Honolulu.",
 ["The wandering artist","The gentle free spirit","The quiet aesthete"],
 "I do not need a plan. I need good light and good company."),
("ESTP","The Daring Dynamo","Explorers","#d97706","You do not watch life from the sidelines. You are already in the game.",
 "ESTPs are energetic, perceptive risk-takers who live for action and results. Charming, direct and impossible to bore.",
 ["Bold, fast decision-making","Charisma and persuasion","Reading people instantly","Thriving under pressure"],
 "Think one step past the thrill. ESTPs grow when they consider consequences before the leap.",
 "ESTPs love with intensity and fun — adventures, laughter, chemistry. They need excitement, honesty and a partner who can keep pace.",
 "The friend who turns any night into a story. ESTPs bring energy, generosity and zero dull moments.",
 ["Sales leader","Entrepreneur","Paramedic","Athlete / coach","Negotiator"],
 "A fast, sunny, opportunity-packed city — Miami, Las Vegas or Houston.",
 ["The charming rogue","The action-movie lead","The deal-closer"],
 "Rules are just the starting negotiation."),
("ESFP","The Joyful Performer","Explorers","#f59e0b","You were born to light up rooms — and you generously share the spotlight.",
 "ESFPs are spontaneous, warm entertainers who live fully in the moment. They turn everyday life into a celebration and everyone into a friend.",
 ["Infectious joy and energy","People skills that sparkle","Practical common sense","Generosity and warmth"],
 "A little planning protects a lot of fun. ESFPs grow when they handle boring tasks before they become emergencies.",
 "ESFPs love expressively and playfully, showering partners with attention and experiences. They need appreciation, affection and shared fun.",
 "The life of every party and the first to show up with balloons. ESFP friendship is pure sunshine.",
 ["Performer","Event host","Sales / PR","Teacher","Tour guide"],
 "A vibrant, warm, social city — Miami, Los Angeles or New Orleans.",
 ["The scene-stealing star","The beloved entertainer","The sunshine friend"],
 "Life is short. Dance first, plan later."),
]
GROUPS = {
 "Analysts": ("#5b5bd6","Strategic minds who love systems, logic and big ideas."),
 "Diplomats": ("#1f9d8a","Empathetic idealists driven by meaning and connection."),
 "Sentinels": ("#3a7bd5","Reliable organizers who keep communities running."),
 "Explorers": ("#e08a2e","Spontaneous doers who live fully in the moment."),
}

# ---------- Extended character-page copy (2026-12-31) ----------
# build.py renders one short archetype template for all 16 character pages.
# The long-form ISTP sections below live here next to the type data and are
# rendered by that template just before the page's existing call-to-action
# links, so metadata, H1, hero and internal links stay exactly as they are.
# _append_character_extra() is only a safety net for an already generated
# site/ tree that was not rebuilt: it never raises and never duplicates.
import atexit, os

CHARACTER_EXTRA = {
"istp": """<h2>ISTP characters in fiction: named examples</h2>
<p>Typings of fictional characters are interpretations, not canon — no studio publishes an official MBTI sheet for its cast. These are the names readers most often land on when they search for ISTP characters, and each one shows a different face of the type.</p>
<ul>
<li><b>James Bond</b> (the Bond films and novels) — cool under fire, reads a room in seconds, improvises with whatever is on the table. The template for the ISTP action lead: competence first, talk second.</li>
<li><b>Jason Bourne</b> (the Bourne series) — defined by what he can do with his hands and how fast he reads a threat. His arc is about reclaiming an identity, not about winning an argument.</li>
<li><b>Arya Stark</b> (Game of Thrones) — learns by doing, survives by noticing, and trusts her own skill over anyone's plan for her.</li>
<li><b>John Wick</b> (the John Wick films) — minimal dialogue, maximum precision. The films even show his craft: he builds, prepares and fixes, then acts.</li>
<li><b>Indiana Jones</b> (the Indiana Jones films) — the professor who is really a field improviser, happier inside the problem than in the lecture hall.</li>
<li><b>Spike Spiegel</b> (Cowboy Bebop) — detached, observant, allergic to fuss, and quietly the most capable person in every room he drifts into.</li>
</ul>
<p>What unites them is not silence. It is a preference for handling life directly: tools, bodies, machines, terrain, the problem right in front of them.</p>
<h2>How to tell a character is ISTP (it is not just the quiet)</h2>
<p>Writers often shorthand ISTP as "the quiet one with a weapon," which flattens the type. Silence is only the surface. Look for what sits underneath it:</p>
<ul>
<li><b>They solve with their hands.</b> When a scene needs a fix, the ISTP character kneels down and does it instead of explaining what should be done.</li>
<li><b>They get calmer as the stakes rise.</b> Panic is for other people; their voice flattens and their movements get more economical under pressure.</li>
<li><b>They improvise rather than follow the plan.</b> Rules are a starting point, not a script. If the procedure is slower than the fix, they route around it.</li>
<li><b>They show care through action.</b> An ISTP character rarely says "I was worried." They show up, fix the thing, stand between you and the danger, then change the subject.</li>
</ul>
<p>Two false positives. A character who is quiet because they are shy or socially anxious is not automatically ISTP — shyness is fear of judgment, introversion is about energy. And a character who is quiet because they are setting a long trap usually reads as INTJ, not ISTP.</p>
<p>A quick test: give the character a spare hour and a broken machine. An ISTP opens the machine. An INTJ opens the blueprint. An INTP opens a theory about machines.</p>
<h2>ISTP vs ISTJ characters</h2>
<p>Both are practical, both are quiet, both get things done — so they are constantly confused. The difference is what they trust. An <a href="/mbti-characters/istj/">ISTJ character</a> trusts the proven method: the checklist, the regulation, the way it has always been done correctly. An ISTP character trusts the evidence of their own hands and will break the procedure if the procedure is slower than the fix.</p>
<p>Watch how they handle a rule. The ISTJ enforces it and feels responsible for the standard; the ISTP asks whether it works. Neither is the villain — the ISTJ keeps the institution standing, the ISTP keeps it from becoming a museum.</p>
<h2>ISTP vs INTP characters</h2>
<p>These two share the same cool, detached surface and the same habit of vanishing into a rabbit hole, so the tell has to be sharper. An <a href="/mbti-characters/intp/">INTP character</a> chases the model: why the thing works, what principle explains it, what else it implies. The ISTP chases the result: does it work, can I make it work better, what happens when I push it.</p>
<p>Put both in a workshop. The INTP builds three prototypes and a theory and finishes none of them; the ISTP builds one, tests it until it breaks, fixes the break and hands you something that runs. INTP curiosity aims at understanding, ISTP curiosity at mastery of the physical world.</p>
<h2>Common ISTP growth arcs</h2>
<p>ISTP characters are defined by competence and independence, so their arcs circle the same three tensions.</p>
<ul>
<li><b>From lone wolf to teammate.</b> The character who refuses help learns that letting people in does not slow them down. Watch for the moment they hand someone else the tool.</li>
<li><b>From action to words.</b> The character who never explains themselves discovers the cost of silence — the ally who felt shut out — and finally says the uncomfortable sentence out loud.</li>
<li><b>From detachment to commitment.</b> The character who can walk away from anything chooses to stay for a person, a crew or a cause. Staying is the hardest action for an ISTP, which is why it is the climax.</li>
</ul>
<h2>ISTP characters FAQ</h2>
<h3>Who is the most famous ISTP character?</h3>
<p>James Bond and Jason Bourne come up most often, along with Arya Stark and John Wick. None of these typings are official; they are widely shared readings of how the characters behave.</p>
<h3>Are ISTP characters always silent?</h3>
<p>No. Many talk easily about a machine, a sport or a problem they care about. What they skip is small talk about feelings and process, not speech itself.</p>
<h3>Why are so many ISTP characters action heroes?</h3>
<p>Because crisis calm, improvisation and physical skill are exactly what an action plot rewards — and because a character who feels deeply and shows almost nothing is a gift to a writer.</p>
<h3>Is Batman an ISTP?</h3>
<p>He is often typed ISTP for his hands-on detective work and gadget craft, and often INTJ for his long-range planning. Ask which version you are watching: the tactician reading the room, or the strategist three moves ahead.</p>
<h3>How do I know if a character I am writing is ISTP?</h3>
<p>Give them a problem with a physical component and watch what they do first. If they reach for a tool before a plan, and get calmer as the pressure rises, you are probably writing an ISTP.</p>
<p>Want to see whether you share their wiring? <a href="/mbti-test/">Take the free 60-question test</a>, then read the <a href="/mbti/istp/">full ISTP type guide</a> or browse <a href="/mbti-characters/">all sixteen character pages</a>.</p>
""",
}

def _append_character_extra():
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site", "mbti-characters")
    for slug, extra in CHARACTER_EXTRA.items():
        path = os.path.join(base, slug, "index.html")
        try:
            with open(path, encoding="utf-8") as f:
                doc = f.read()
        except OSError:
            continue
        marker = '<p><a class="btn" href="/mbti-test/">Which type are you?</a>'
        if marker not in doc or extra.strip() in doc:
            continue
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(doc.replace(marker, extra + marker, 1))
        except OSError:
            continue

atexit.register(_append_character_extra)
