"""Writes data/kb/articles.json and data/kb/eval_questions.json.
The bank ("Acme Bank") and all policies are fictional/synthetic."""
import json
from pathlib import Path

A = [
 ("Card delivery times", "New cards usually arrive within 3-5 working days in the UK/EU and 7-10 working days elsewhere. You can track your card under Cards > Track delivery in the app. If it has not arrived after 15 working days, contact support to have it reissued free of charge."),
 ("Activate your new card", "To activate a card, open the app, go to Cards, select your new card and tap Activate. You can also activate it by making a chip-and-PIN payment or ATM withdrawal. Activation takes effect immediately."),
 ("Reset or change your card PIN", "You can view or change your PIN in the app under Cards > Card details > PIN. You will need to confirm your identity with biometrics or your passcode. After three wrong PIN attempts at a terminal the card is temporarily blocked; unblock it in the app."),
 ("Lost or stolen card", "If your card is lost or stolen, freeze it immediately in the app under Cards > Freeze, then order a replacement. A frozen card can be unfrozen if you find it. Replacement cards are free and arrive within 3-5 working days. Report fraudulent transactions through the app."),
 ("Why was my card payment declined?", "Common reasons for a declined payment are insufficient funds, a frozen card, exceeding your card limit, an expired card, or incorrect PIN or CVV. Check your balance and card status in the app. For online payments, make sure the billing address matches your account."),
 ("Cash withdrawal fees", "You can withdraw up to 200 per month from ATMs without a fee. Beyond that allowance, a 2% fee applies, with a minimum of 1.50. Withdrawals at ATMs outside your home region may carry an additional operator fee charged by the ATM owner."),
 ("Foreign currency payments and exchange rates", "Card payments and withdrawals in a foreign currency are converted at the Mastercard wholesale exchange rate with no markup on weekdays. A 1% markup applies on weekends. You can see the rate used on each transaction in the app."),
 ("Top up by bank transfer", "To add money by bank transfer, open Accounts > Add money > Bank transfer and use your account number and sort code or IBAN. Transfers from other UK banks usually arrive within minutes; international transfers take 1-3 working days."),
 ("Top up by debit or credit card", "You can add money using a debit card under Accounts > Add money > Card. Debit card top-ups are instant. Credit card top-ups are not supported. A single top-up is limited to 5,000."),
 ("Top-up failed or still pending", "If a top-up failed, the money should return to your original account within 3-5 working days. A pending top-up can take up to 24 hours to complete. If it is still pending after 24 hours, contact support with the transaction reference."),
 ("Transfer has not arrived", "Domestic transfers normally arrive in under 2 hours. International transfers take 1-5 working days depending on the destination and intermediary banks. Check the transfer status in the app, and contact support if it has not arrived after the stated time."),
 ("Transfer fees", "Domestic transfers are free. International transfers cost a flat 3 plus 0.5% of the amount, shown before you confirm. Instant transfers to external accounts may carry a small fee displayed at the confirmation screen."),
 ("Pending transactions", "A pending transaction is a payment authorised by the merchant but not yet settled. It usually clears in 1-5 working days. Pending card payments reduce your available balance. Some merchants such as hotels and car rentals place holds that take longer to release."),
 ("Dispute an unrecognised transaction", "If you see a transaction you do not recognise, tap it in the app and select Report a problem. Freeze your card if you suspect fraud. We review disputes within 10 working days and may issue a temporary refund while we investigate."),
 ("Refund status", "Refunds from merchants take 5-10 working days to appear after the merchant approves them. Check that the merchant has actually issued the refund. If it has been more than 10 working days, contact support with the merchant's refund confirmation."),
 ("Update your personal details", "You can change your address, phone number and email under Profile > Personal details. Changing your legal name requires a document upload for verification. Address changes may require proof of address such as a utility bill."),
 ("Verify your identity", "To verify your identity, upload a photo of a valid passport, driving licence or national ID, then take a short selfie video. Verification usually takes a few minutes but can take up to 24 hours. Blurry or expired documents are rejected."),
 ("Close your account", "To close your account, withdraw or transfer your remaining balance, then go to Profile > Account > Close account. Closure takes up to 5 working days. Any direct debits and standing orders must be cancelled first."),
 ("Forgotten passcode", "If you forgot your app passcode, tap Forgot passcode on the login screen and verify your identity with a selfie and a code sent to your phone. You will then be able to set a new passcode. This does not affect your card or balance."),
 ("Contactless payments not working", "If contactless is not working, make sure your card is activated and not frozen. For security, a chip-and-PIN payment is occasionally required after several contactless payments in a row; this resets the counter. Contactless is limited to 100 per payment."),
 ("Apple Pay and Google Pay", "Add your card to Apple Pay or Google Pay from the app under Cards > Add to wallet, or from your wallet app. Your card must be active. Payments made through a wallet are protected the same way as physical card payments."),
 ("ATM kept my card", "If an ATM retained your card, freeze it in the app straight away and order a replacement. Contact the bank that owns the ATM during opening hours; they may be able to return it. Do not use a card the ATM returned after it was retained unless support confirms it is safe."),
 ("Card spending and withdrawal limits", "Default limits are 1,000 per day for card payments and 400 per day for ATM withdrawals. You can lower or temporarily raise limits in the app under Cards > Limits. Increases above 5,000 per day need extra verification."),
 ("Order a physical card", "To order a physical card, go to Cards > Order card and choose the design and delivery address. Your first physical card is free; replacements are free if lost, stolen or damaged. Expedited delivery costs 10."),
 ("Virtual cards", "Virtual cards can be created instantly under Cards > Add virtual card. Use them for online shopping. You can set a spending limit, make them single-use, or delete them at any time. They are available immediately and work with Apple Pay and Google Pay."),
 ("Wrong exchange rate or extra currency charge", "If you were charged in a different currency, the merchant may have used dynamic currency conversion. Always choose to pay in the local currency. Compare the rate shown in the app with the transaction date. Contact support if the rate differs from the wholesale rate."),
 ("Direct debits", "To set up a direct debit, give the company your account number and sort code. You can view and cancel direct debits under Accounts > Direct debits. Cancelling in the app does not cancel what you owe the company, so notify them as well."),
 ("Receive your salary", "Share your account number and sort code with your employer to receive your salary. Salary usually arrives on the payday agreed with your employer. Qualifying salary deposits can unlock early-pay features in the app."),
 ("Who can open an account", "You must be 18 or older, a resident of a supported country and have a valid ID to open an account. The list of supported countries is available in the app help center. Residents of other countries can join the waiting list."),
 ("Cancel or edit a transfer", "A transfer can be cancelled only while it is still scheduled or pending. Open the transfer in the app and tap Cancel. Once a transfer is completed it cannot be reversed; contact the recipient or support to request a return."),
]
docs = [{"id": i + 1, "title": t, "text": x} for i, (t, x) in enumerate(A)]

Q = [
 (1, "My new card still hasn't shown up, how long should I wait?"),
 (2, "How do I turn on the card I just received?"),
 (3, "I forgot my PIN number, can I see it again?"),
 (4, "I think someone stole my wallet with my card in it"),
 (5, "Why did the shop say my payment was declined?"),
 (6, "Is there a charge for taking cash out of an ATM?"),
 (7, "What exchange rate do you use when I pay abroad?"),
 (8, "How can I put money into my account from another bank?"),
 (9, "Can I add funds using my debit card?"),
 (10, "I topped up but the money is still pending"),
 (11, "I sent money to my friend abroad and it hasn't reached them"),
 (12, "How much do you charge for international transfers?"),
 (13, "What does it mean when a transaction says pending?"),
 (14, "There's a payment on my statement I never made"),
 (15, "The merchant said they refunded me but I can't see it"),
 (16, "I moved house, how do I change my address?"),
 (17, "What documents do I need to prove who I am?"),
 (18, "I want to shut down my account"),
 (19, "I can't remember the code to open the app"),
 (20, "Tap to pay isn't working on my card"),
 (21, "How do I add my card to my iPhone wallet?"),
 (22, "The cash machine swallowed my card"),
 (23, "How do I raise my daily spending limit?"),
 (24, "Can I get a physical card instead of just the app card?"),
 (25, "Can I make a disposable card number for online shopping?"),
 (26, "I was charged in the wrong currency and the rate looks off"),
 (27, "How do I cancel a subscription that's taken by direct debit?"),
 (28, "What details do I give my employer so I get paid?"),
 (29, "Am I old enough to open an account? I'm 17"),
 (30, "I sent a transfer by mistake, can I stop it?"),
]
ev = [{"question": q, "article_id": a} for a, q in Q]

out = Path(__file__).resolve().parents[1] / "data" / "kb"
out.mkdir(parents=True, exist_ok=True)
(out / "articles.json").write_text(json.dumps(docs, indent=2), encoding="utf-8")
(out / "eval_questions.json").write_text(json.dumps(ev, indent=2), encoding="utf-8")
print(len(docs), "articles,", len(ev), "eval questions")
