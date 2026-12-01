GUIDES = [
{
"slug": "about-the-data",
"title": "About the Data: How Self-Driving Crash Reports Work",
"desc": "Where these crash reports come from, what companies must report, and what the numbers can and cannot tell you.",
"body": """
<p>All crash reports on this site come from the U.S. National Highway Traffic Safety Administration (NHTSA). In 2021 NHTSA issued a <b>Standing General Order</b> that requires companies to report certain crashes involving vehicles with automated driving systems or Level 2 driver-assistance systems. The order has been updated since then, and NHTSA publishes the reports as public data files.</p>
<h2>Two kinds of systems</h2>
<p><b>Automated Driving Systems (ADS)</b> drive the car themselves in certain conditions, with no human driver required. Robotaxis are the best-known example. On this site they are under <a href="/robotaxi/">Robotaxis</a>.</p>
<p><b>Level 2 driver-assistance systems (ADAS)</b> steer and control speed at the same time, but a human driver must watch the road and be ready to take over at all times. Examples include Tesla Autopilot and Full Self-Driving (Supervised), GM Super Cruise and Ford BlueCruise. They are under <a href="/driver-assist/">Autopilot &amp; driver assist</a>.</p>
<h2>What a report means, and what it does not</h2>
<ul><li>A report means the system was in use around the time of a crash. It does <b>not</b> mean the system caused the crash. Many reports describe the automated vehicle being hit by another driver.</li>
<li>Counts are <b>not adjusted for miles driven</b>. A company with thousands of vehicles on the road will naturally file more reports than one with a few dozen.</li>
<li>Companies learn about crashes in different ways (telematics, customer complaints, police reports), so reporting is not identical across companies.</li>
<li>Companies may withhold some details as confidential business information. Those parts appear in brackets or are left out.</li>
<li>A crash can be reported more than once as new information arrives. We keep the latest version of each incident.</li></ul>
<h2>How often we update</h2>
<p>Our site checks for new NHTSA files every day and rebuilds automatically. NHTSA itself publishes new reports periodically, so recent months can keep growing for several weeks.</p>
""",
"faq": [("Is this official government data?", "Yes, the reports are published by NHTSA. This website is independent and organizes the public data."),
        ("Why do some reports say [XXX]?", "Companies can withhold some details, such as exact locations, as confidential. NHTSA publishes the report with those parts removed.")],
},
{
"slug": "self-driving-vs-autopilot",
"title": "Self-Driving vs. Autopilot: What Is the Difference?",
"desc": "Robotaxis, Autopilot, Full Self-Driving (Supervised), Super Cruise: a plain-English guide to the levels of driving automation.",
"body": """
<p>The words "self-driving", "autopilot" and "driverless" are often used as if they mean the same thing. They do not, and the difference matters for safety.</p>
<h2>The levels of driving automation</h2>
<p>Engineers use a scale from <b>Level 0</b> (no automation) to <b>Level 5</b> (the car can drive itself anywhere). The most important line is between Level 2 and Level 3:</p>
<ul><li><b>Level 1-2 (driver assistance):</b> the car can help with steering and speed, but <b>you are the driver</b>. You must keep watching the road and be ready to take over immediately.</li>
<li><b>Level 3:</b> the car drives itself in limited conditions and the human can look away, but must take over when the system asks.</li>
<li><b>Level 4:</b> the car drives itself within a defined area or set of conditions with no human needed. Most robotaxis are Level 4.</li>
<li><b>Level 5:</b> the car can drive itself everywhere, in all conditions. No consumer vehicle does this today.</li></ul>
<h2>Where common systems fit</h2>
<p>Driver-assistance features sold on consumer cars, such as Tesla Autopilot and Full Self-Driving (Supervised), GM Super Cruise and Ford BlueCruise, are <b>Level 2</b>: the driver is responsible. Robotaxi services that carry passengers with no one behind the wheel operate automated driving systems at <b>Level 4</b> in specific cities.</p>
<p>On this site, Level 2 crash reports are in <a href="/driver-assist/">Autopilot &amp; driver assist</a> and automated driving system reports are in <a href="/robotaxi/">Robotaxis</a>.</p>
""",
"faq": [("Is Tesla Full Self-Driving actually self-driving?", "The consumer version is sold as Full Self-Driving (Supervised) and is a Level 2 system: the driver must supervise it at all times."),
        ("Are robotaxis fully driverless?", "Many operate with no one in the driver's seat inside their service area, often with remote support staff who can assist.")],
},
{
"slug": "are-robotaxis-safe",
"title": "Are Robotaxis Safe? What the Crash Data Can and Cannot Show",
"desc": "A balanced look at robotaxi safety: what NHTSA crash reports show, why raw counts mislead, and what to look for.",
"body": """
<p>It is the question everyone asks. The honest answer is that crash <b>counts</b> alone cannot settle it, but the reports still tell you a lot.</p>
<h2>Why raw counts can mislead</h2>
<p>A company that drives millions of miles a month will report more crashes than one that drives a few thousand, even if it is safer per mile. NHTSA's data does not include miles driven, so comparing companies by number of reports alone is not fair. Some companies publish their own mileage and safety studies, which can help add context, but those are not independently verified by NHTSA.</p>
<h2>What the reports do show</h2>
<ul><li><b>Severity:</b> how many reports involve injuries or fatalities versus property damage only.</li>
<li><b>Crash types:</b> what the vehicle collided with (cars, cyclists, pedestrians, fixed objects).</li>
<li><b>Patterns:</b> whether reports are rising or falling month to month, and where they happen.</li>
<li><b>Narratives:</b> many robotaxi reports describe what happened, often showing the automated vehicle stopped or being struck by another vehicle.</li></ul>
<h2>How to use this site</h2>
<p>Look at a company's page to see its trend and severity mix, check the city where you live, and read the narratives. Treat every number as a starting point, not a verdict. See the full <a href="/guides/about-the-data/">notes about the data</a>.</p>
""",
"faq": [("Do robotaxis crash more than human drivers?", "The NHTSA data cannot answer this by itself because it does not include miles driven. Comparisons need mileage data and careful methods."),
        ("Why are most robotaxi crash reports in a few cities?", "Because that is where companies operate the most vehicles.")],
},
{
"slug": "crash-with-a-robotaxi",
"title": "What to Do If You Are in a Crash With a Robotaxi",
"desc": "Step-by-step advice if your car, bike or you are involved in a collision with a driverless vehicle.",
"body": """
<p>Crashes with driverless vehicles are handled much like any other crash, with a few extra steps.</p>
<h2>1. Make sure everyone is safe</h2>
<p>Check for injuries and call 911 if anyone is hurt or if the vehicles block traffic. Move to a safe place if you can.</p>
<h2>2. Do not argue with the car</h2>
<p>Robotaxis usually have a way to reach remote support, such as a button, screen or phone line inside or on the vehicle. Passengers inside can contact support through the service's app or in-car controls.</p>
<h2>3. Document everything</h2>
<p>Take photos of both vehicles, the scene, road signs, the robotaxi's fleet number and license plate, and any damage. Write down the time and exact location. Get names and contacts of witnesses.</p>
<h2>4. Report it</h2>
<p>File a police report if required in your state. Contact your insurance company. The robotaxi operator also has to report qualifying crashes to NHTSA, but you can submit your own complaint at <a href="https://www.nhtsa.gov/report-a-safety-problem" rel="nofollow noopener" target="_blank">nhtsa.gov</a>.</p>
<h2>5. Contact the operator</h2>
<p>Each robotaxi company has a process for crash claims. Ask for a claim number and keep copies of all messages.</p>
""",
"faq": [("Who is responsible in a robotaxi crash?", "It depends on the facts and on state law. The operating company, other drivers or others may be responsible. Talk to your insurer or a lawyer for advice on your case."),
        ("Do robotaxis record video?", "Most automated vehicles record sensor and camera data. Ask the operator to preserve the data from your crash.")],
},
{
"slug": "autopilot-safety-tips",
"title": "Using Autopilot or Driver Assist Safely: 8 Practical Tips",
"desc": "Practical tips for drivers using Level 2 systems like Tesla Autopilot, FSD (Supervised), Super Cruise and BlueCruise.",
"body": """
<p>Level 2 systems can reduce fatigue on long drives, but the driver stays responsible. Many crash reports involve situations these systems are known to find difficult.</p>
<ol><li><b>Keep your eyes on the road.</b> The system can disengage or make a mistake with little warning.</li>
<li><b>Keep hands ready.</b> Even hands-free systems expect you to take over immediately.</li>
<li><b>Use it where it is designed to work.</b> Many systems are intended mainly for divided highways. Read your owner's manual.</li>
<li><b>Be extra careful near stopped vehicles and emergency scenes.</b> Watch for flashing lights, cones and stopped cars in your lane.</li>
<li><b>Watch intersections and cross traffic.</b> Take over early when approaching complex junctions.</li>
<li><b>Bad weather and faded lane lines</b> make the system less reliable. Drive manually when visibility is poor.</li>
<li><b>Install software updates</b> and check for recalls on your vehicle.</li>
<li><b>Never misuse it.</b> Do not use devices to trick driver monitoring, and never sit outside the driver's seat.</li></ol>
<p>See the reports for <a href="/driver-assist/">driver-assist crashes</a> to understand real-world situations.</p>
""",
"faq": [("Can I take a nap or use my phone with Autopilot on?", "No. Level 2 systems require you to supervise the road at all times."),
        ("Does driver assist make driving safer?", "It can help in some situations, but only when the driver stays attentive. Misuse increases risk.")],
},
{
"slug": "where-robotaxis-operate",
"title": "Where Do Robotaxis Operate in the U.S.?",
"desc": "Robotaxi crash reports show where driverless vehicles are on the road. See the cities with the most self-driving activity.",
"body": """
<p>Robotaxi services launch city by city. Crash reports filed with NHTSA are one public signal of where automated vehicles are driving the most, since companies report crashes wherever their vehicles operate.</p>
<h2>How to read the city pages</h2>
<p>Our <a href="/cities/">city pages</a> list every reported crash in a city, the companies involved, severity and monthly trends. A rise in reports often follows a service expansion in that city, not necessarily a drop in safety.</p>
<h2>What changes over time</h2>
<p>Companies add new cities, expand service areas, launch highway driving and test in new weather conditions. Check the monthly reports to see when activity in a city starts to grow.</p>
<p>Service areas change often, so always check the operator's own website for where rides are currently available.</p>
""",
"faq": [("Which city has the most robotaxi crash reports?", "See our cities page, which ranks cities by the number of reports in the NHTSA data."),
        ("Can I ride a robotaxi in my city?", "Check the operator's app or website. Service areas change frequently.")],
},
]
