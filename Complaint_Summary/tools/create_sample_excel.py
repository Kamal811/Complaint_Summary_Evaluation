import pandas as pd

data = {
    "complaint": [
        "I was charged twice for my subscription and support hasn't responded in 3 days.",
        "The product arrived damaged and the screen is cracked. I need a replacement.",
        "My internet is down intermittently; this affects business operations and is critical.",
        "I opened a savings account last week, but my online banking access is still not activated. This is causing delays in my transactions.",
        "The credit card I applied for was approved, but the interest rate quoted is much higher than what was promised during the application process.",
        "I tried to transfer money from my checking account to my mortgage account, but the online banking system showed an error and the funds are stuck.",
        "My debit card was declined at a store, even though I have sufficient balance. The bank says it's a temporary issue, but it's happened multiple times.",
        "I received a loan statement with incorrect interest calculations, leading to overpayment. I need a refund and corrected statement.",
        "The mobile banking app crashes every time I try to view my account balance. This is frustrating as I rely on it for daily banking.",
        "I reported a fraudulent transaction on my account two weeks ago, but the investigation is still pending and my money hasn't been refunded yet.",
        "The branch teller was rude and unhelpful when I asked about opening a joint account. They didn't explain the fees properly.",
        "My auto loan payment was deducted twice this month, and the bank hasn't responded to my dispute email.",
        "The ATM at the main branch dispensed the wrong amount of cash, and now my account balance is incorrect.",
        "I applied for a personal loan online, but the application status hasn't updated in over a week, and I can't reach customer service by phone.",
        "The bank's website is down during peak hours, preventing me from paying bills or checking statements online.",
    ]
}

df = pd.DataFrame(data)
df.to_excel("complaints.xlsx", index=False)
print("Created sample complaints.xlsx with 15 descriptive retail banking complaints in current folder.")
