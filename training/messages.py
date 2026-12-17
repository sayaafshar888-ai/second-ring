"""Sample enquiries, written for this demo. No real customer messages.

TEST is kept apart and is never used for training.
"""
INTENTS = ["emergency", "quote", "booking", "maintenance", "not_customer"]

TRAIN = {
"emergency": """water is pouring through my kitchen ceiling right now please help
pipe burst in the basement and it is flooding fast
there is no heat and it is freezing with a baby in the house
we smell gas near the boiler what do we do
sparks are coming out of the electrical panel
our toilet is overflowing and will not stop
the water heater is leaking all over the garage floor
sewage is backing up into the bathtub urgent
tree fell on the roof and rain is coming in
power went out in half the house and the outlet is burning hot
urgent leak under the sink cannot shut the valve off
help the furnace stopped working tonight and it is below zero
ceiling is dripping badly and getting worse by the minute
I need someone immediately the pipe is spraying water everywhere
the breaker keeps tripping and I smell smoke
main water line broke in the front yard water everywhere
air conditioning died and my elderly mother is overheating
storm ripped shingles off and water is coming into the bedroom
emergency flooding in laundry room please call now
no hot water and the tank is hissing and leaking
water everywhere in the kitchen what should I do
there is a leak behind the wall and the floor is soaked
our boiler is dead and it is snowing outside
no heat in the house since last night please hurry
the roof started leaking in three places during the storm
I can hear sizzling from an outlet and it smells like burning
toilet is flooding the hallway and the valve is stuck
the basement has two inches of water and it keeps rising
pipe froze and cracked water is running down the stairs
we have no power and something smells burnt
carbon monoxide alarm went off near the furnace
the sink will not stop running and is overflowing
ac is out and it is a hundred degrees inside with a newborn
urgent the drain is backing up and the water is dirty
a branch broke through the roof last night
the water heater burst and the garage is soaked
please hurry the leak is getting bigger
the outlet caught fire for a second and now it is black
we have no running water at all this morning
hot water is spraying from the valve and we cannot get near it""",
"quote": """how much would it cost to replace a water heater
can I get a quote for a new roof on a three bedroom house
looking for an estimate to rewire our kitchen
what do you charge to install a ceiling fan
please send me pricing for a new air conditioning system
I would like a free estimate for bathroom remodeling
we are comparing prices for gutter replacement
what is the rough price of a tankless heater installed
could you quote replacing twelve windows
need an estimate for repairing siding on one wall
how much for a new furnace in a small house
we want a bid to finish the basement including plumbing
I am collecting quotes for solar panels on a garage roof
what would a full bathroom renovation cost
is there a charge for an estimate on a heat pump
interested in the cost of upgrading our electrical panel
price to move a gas line for a new stove
can you give me a ballpark figure for replacing old pipes
estimate needed for an outdoor lighting project
how much do you usually charge for drain replacement
how much is a new boiler these days
could someone give me a price for painting gutters and fixing them
I want to know the cost before I decide on a new roof
what is your hourly rate
do you give free estimates
looking for a quote on adding two outlets in the garage
any idea what it costs to replace a shower valve
what would you charge for a new toilet and fitting
can you estimate the cost of heating for an extension
we got one quote already and want to compare
rough cost to replace the thermostat and wiring
how expensive is it to switch from gas to a heat pump
please price up a new kitchen sink and tap
budget is limited what does a small roof repair cost
quote for insulation and new ducts please
what is the total price for a water softener with installation
send me an estimate for replacing the front door lights
how much to remove an old oil tank
cost of a second bathroom on the upper floor
could I have a written quote for the insurance company""",
"booking": """can someone come Tuesday morning to look at the sink
I would like to book an appointment for next week
are you available on Friday afternoon
please schedule a visit to fix our thermostat
what times do you have open this Thursday
I want to set up a visit for a dripping faucet
can we move my appointment to Monday
could a technician stop by tomorrow after four
book me in for a repair on the dishwasher line
is there a slot this weekend to fix a light switch
I need to arrange a time for a toilet repair
when is your next available appointment
please put me down for Wednesday at nine
can you send somebody on the fifteenth
I would like to confirm my visit for Saturday
do you have an opening early next week for a small repair
schedule a technician for the garbage disposal please
we are home all day Monday can you come then
need to reschedule the visit we booked
what day could you come to replace an outlet
is anyone free to come by this week
Tuesday after work would suit me for the repair
can I have the first appointment in the morning
I would like to arrange a visit for a leaking tap
what time will the technician arrive on Thursday
do you work on Sundays I need a visit
can you fit me in before the holidays
please call me to set a date for the job
we would like someone to come and fix the doorbell next week
can I change my booking from morning to afternoon
could you come on the third of the month
I am only home in the evenings can you visit then
please cancel Wednesday and book Thursday for me
when can you start the small repair we talked about
available any day after ten for a visit
I need a time slot for the washing machine hookup
can a person pass by today to look at a switch
let me know which day works for your team
we agreed on a repair please pick a day
hoping to get on your schedule this month""",
"maintenance": """it is time for our yearly furnace tune up
do you offer a maintenance plan for air conditioning
I want my boiler serviced before winter
annual inspection for the heating system please
how often should the water heater be flushed
we would like to renew our service agreement
looking for regular gutter cleaning twice a year
can you check our system before the summer season
need a routine filter change and checkup
do you have a yearly service contract
please remind me when the next tune up is due
we need a seasonal checkup for two units
interested in preventive maintenance for a rental property
the furnace works fine but has not been serviced in two years
roof inspection just to be safe before the rainy season
is a drain cleaning plan available every six months
I would like to sign up for the annual service membership
our warranty requires a yearly inspection of the heat pump
general checkup of the electrical system in an older home
clean the dryer vent and ducts as we do each year
we have not had the heating serviced for a while
can you service our boiler every year
looking for a company to maintain heating in four apartments
it is that time of year again for the furnace checkup
do you clean and check air conditioners before summer
I want a yearly check of my roof and gutters
what does your maintenance plan include
we moved in recently and would like a full system checkup
do you do preventive service for water heaters
sign me up for regular service visits
the filter light is on and it is due for a service
we need somebody to maintain the pumps in our building
please renew my annual plan
spring cleaning for the air conditioning unit
is there a discount for members of the service plan
how many tune ups per year do you recommend
the boiler is fine we just want the regular inspection
quarterly inspection for a small office
could you flush the radiators as part of the yearly service
winter check for our heating and pipes""",
"not_customer": """we can get your website to page one of google
boost your business with our seo services
I have qualified leads for contractors in your area
are you interested in a business loan with fast approval
our agency builds websites for small companies
increase your online reviews with our marketing software
we offer bookkeeping and payroll for contractors
hello dear I would like to discuss a partnership opportunity
get more customers with facebook ads managed by us
I am applying for a job do you have any openings for installers
are you hiring apprentices this year
we sell wholesale parts and would like to be your supplier
your domain is about to expire renew it here
congratulations you have been selected for an award
would you like to sell your company we have buyers
reach out to learn about our call center services
we provide truck wraps and uniforms for your crew
special offer on business insurance this month
can I interview you for a school project about trades
our app helps contractors send invoices try a free demo
we noticed your website has some errors that hurt your ranking
grow your company with our email marketing
can I send you my resume I have five years of experience as an electrician
quick question about who handles your advertising
we provide funding for small businesses in two days
our team can answer your phones day and night
I represent a supplier of pipes and fittings
special price on ads for local companies
looking for work as a helper or apprentice
would you like to be listed in our directory
we can design a new logo for your company
sponsor our local football team this season
this is a final notice about your google listing
cheap tools and parts shipped to your shop
we buy used vans and trucks from contractors
our software schedules your crew book a demo
I can bring you exclusive leads every month
are you the owner I have a business offer for you
save on card processing fees for your company
join our webinar for contractors about growth""",
}

TEST = {
"emergency": """water is coming out of the wall and I cannot stop it
the house is flooding please send someone right now
strong gas smell in the hallway
our heating died tonight and the kids are freezing
smoke coming from an outlet in the living room
roof is leaking badly during this storm
burst pipe upstairs need help immediately
toilet overflowing onto the bathroom floor""",
"quote": """what would it cost to replace our old boiler
can you give me an estimate for new gutters
how much do you charge to install three outlets
looking for a price on a new bathroom
please quote a roof replacement for a small house
is the estimate free for a new air conditioning unit
we need a bid for replacing the kitchen plumbing
ballpark price for a heat pump""",
"booking": """do you have any time on Wednesday afternoon
I want to schedule a repair for next Monday
can a technician come tomorrow morning
please move our visit to Friday
when could you come to fix a dripping tap
book an appointment for the light in the hallway
are you open for a visit this Saturday
need to set a time to repair the shower""",
"maintenance": """we need the annual tune up for our heating
do you have a maintenance plan for a small building
please inspect the furnace before winter starts
our yearly service is due again
gutter cleaning every spring and autumn
routine checkup for the air conditioning before summer
how do I renew the service contract
filters need changing as part of regular service""",
"not_customer": """we help contractors rank higher on google
do you need funding for your business
I am looking for a job as a plumber are you hiring
our marketing agency can bring you more customers
try our invoicing software for free
we supply tools at wholesale prices
partnership proposal for your company
improve your website and get more reviews""",
}

# Short and informal messages, written after the network was tuned. Scored once.
HARD = {
"emergency": """help!! water all over my floor
heater dead, 20 degrees outside, kids here
somethings burning in the wall by the plug
bathroom is flooding cant turn it off
ceiling just came down, soaked
smells like gas in here""",
"quote": """hey whats a new furnace run these days
ballpark for a roof, 1500 sq ft?
need pricing on 3 new windows
whats your rate for small electrical jobs
can u quote a water heater swap
cost to redo an old bathroom?""",
"booking": """u guys free thurs?
can someone swing by tomorrow
need to push my appt to next week
what time can you get here monday
looking to get on the schedule for a sink fix
any openings this week""",
"maintenance": """due for my yearly ac check
do u guys do service plans
furnace hasnt been looked at in years, works ok
want gutters cleaned every fall
need filters changed regularly
annual boiler service please""",
"not_customer": """we do SEO for plumbers
hi are you hiring
want more leads? lets talk
small biz loans, fast
selling pipe fittings in bulk
we make websites for trades""",
}

def rows(split):
    return [(t.strip(), INTENTS.index(k)) for k, v in split.items() for t in v.splitlines()]
