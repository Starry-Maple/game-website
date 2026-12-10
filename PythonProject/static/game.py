from pyscript import document, when
import time
import asyncio
document.querySelector("#loaded").innerText = "Game ready!"

fizzReward=1.4
powerPoints = 0
fizzClick = 5
fizzPercent = 0
item1bought = 0
item2bought = 0
fizzDownUpgraded = 0
fizzDifficulty = 1
totalCosts=0
item3bought = 0
items = {  # creates dictionary of the items, allowing it to be easily organised and easy to call on.
    "Strong wrists": {
        "name": "Strong wrists",
        "description": "Increases the rate of fizzing per click. Has a cost of:",
        "cost": 3,  # base costs
        "effect": 2,  # the number the affected variable is changed by
        "affects": "fizzClick",  # name of variable the upgrade affects
        "purchased": "item1bought",  # used for the shop function to increase the variable stored here by 1
        "costMultiplier": 1.5,  # used for multiplying the costs with the ramping amounts
    },
    "Tightened seal": {
        "name": "Tightened seal",
        "description": "Slows the rate that the can defizzes. Has a cost of:",
        "cost": 2,
        "effect": 0.5,
        "affects": "fizzDownUpgraded",
        "purchased": "item2bought",
        "costMultiplier": 1.2,
    },
    "Weak tab": {
        "name": "Weak tabs",
        "description":"Increases the reward a can gives once fully fizzed",
        "cost":4,
        "effect": 0.3,
        "affects":"fizzReward",
        "purchased": "item3bought",
        "costMultiplier":1.6

    }
}


def clicked():  # what happens when the can is clicked
    global fizzPercent  # global just tells this subroutine i want to use the global version of the variable and not a local one
    global powerPoints, fizzReward, fizzClick, fizzDifficulty
    fizzPercent += fizzClick  # increases the fizz amount by the fizzclick number
    if fizzPercent >= 80 + 20 * fizzDifficulty:  # if fizz reaches max it gives powerpoints (multiplied by fizzreward multi)
        fizzReward=fizzDifficulty*1.4-0.4
        powerPoints += 1 * fizzReward
        fizzPercent = 0  # resets fizz


def shopping(toBuy,amountBuy):  # used for when shop is opened
    global powerPoints, totalCosts
    totalCosts=0
    while True:
        try:
            for item in items:
                print(items[item]["name"])  # lists all items to user
            buying = toBuy
            if buying == "cancel":  # lets user cancel a purchase
                break
            else:
                print(items[buying]["description"])  # prints description of what the user is buying
                print(items[buying]["cost"])
                while True:
                    amount = amountBuy
                    try:
                        if amount >= 1:
                            break
                        else:
                            print("Must be a number greater or equal to than one.")
                    except:
                        print("Please input a valid number greater than or equal to one.")

                counter = globals()[items[buying]["purchased"]]

                totalCost = 0

                for i in range(amount):
                    totalCost += round(items[buying]["cost"] *
                                       (items[buying]["costMultiplier"] ** (counter + i)))
                print("This will cost you", totalCost, "Power Points.")
                confirm = "yes"
                if confirm == "yes":
                    if powerPoints >= totalCost:  # checks if user can afford the item they're buying
                        globals()[items[buying]["affects"]] += items[buying][
                                                                   "effect"] * amount  # the globals function makes it so that the variable is affected and not the actual affects item in the dictionary
                        globals()[items[buying]["purchased"]] += amount  # tracks how many of said item has been bought
                        powerPoints -= totalCost  # deducts cost from wallet
                        break
                    else:
                        print("broke ass")
                        break
                else:
                    print("ok")
                    break
        except KeyError:
            print("Invalid input.")
    update_display()


def difficulty():
    global fizzDifficulty
    print(
        "Choose a difficulty level. The higher the number you input, the greater the reward, but the higher the amount of clicking and the rate of defizzing.")
    fizzDifficulty = int(input("Default difficulty is one."))
    while True:
        try:
            if fizzDifficulty<1:
                fizzDifficulty=int(input("Must be atleast one."))
            else:
                break
        except:
            fizzDifficulty = int(input("Must be atleast one. Make sure to enter a valid input."))

lastDefizz = time.time()

async def defizz():
    global fizzPercent

    while True:
        if fizzPercent > 0:
            fizzPercent -= (fizzDifficulty * 1.8 - fizzDownUpgraded)

        if fizzPercent < 0:
            fizzPercent = 0

        update_display()

        await asyncio.sleep(0.2)


def update_display():
    fizz = document.querySelector("#fizz-text")
    pp = document.querySelector("#powerpoints")

    fizz.innerText = f"Fizz: {round(fizzPercent, 1)}/{80+20*fizzDifficulty}"
    pp.innerText = f"Power Points: {round(powerPoints,2)} (+{round(fizzDifficulty * 1.4 - 0.4)})"
    document.querySelector("#fizz-bar").style.width = f"{max(0, min(100, fizzPercent / (80 + 20 * fizzDifficulty) * 100))}%"

@when("click", "#can-btn")
def click_can(event):
    clicked()
    update_display()
    feedback = document.querySelector("#click-feedback")

    feedback.innerText = f"+{fizzClick}"
    feedback.style.animation = "none"

    feedback.offsetHeight

    feedback.style.animation = "floatUp 0.8s ease-out forwards"
    return {
        "fizzPercent": fizzPercent,
        "powerPoints": powerPoints
    }

outt = document.querySelector("#output")
@when("click", "#buy-seal")
def buy_seal(event):
    seals = document.querySelector("#buy-seal")
    shopping("Tightened seal",1)
    seals.innerText = "Buy a Tighter Seal - "+str(totalCosts)+"pp"


asyncio.create_task(defizz())