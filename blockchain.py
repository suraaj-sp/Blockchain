MINING_REWARD = 10

genesis_block = {
    "Previous Hash": "",
    "Index": 0,
    "Transactions": []
}
blockchain = [genesis_block]
open_transactions = []
owner = "MAX"
participants = {"MAX"}


def hash_block(block):
    return '-'.join([str(block[key]) for key in block])


def get_balance(participant):
    # Amounts sent: confirmed blocks + pending open transactions
    tx_sender = [
        [
            tx["Amount"] for tx in block["Transactions"] if tx["Sender"] == participant
        ]
        for block in blockchain
    ]
    open_tx_sender = [
        tx["Amount"]
        for tx in open_transactions
        if tx["Sender"] == participant
    ]
    tx_sender.append(open_tx_sender)

    amount_sent = 0
    for tx in tx_sender:
        if len(tx) > 0:
            amount_sent += sum(tx)

    # Amounts received: confirmed blocks only
    tx_recipient = [
        [
            tx["Amount"]
            for tx in block["Transactions"]
            if tx["Recipient"] == participant
        ]
        for block in blockchain
    ]

    amount_received = 0
    for tx in tx_recipient:
        if len(tx) > 0:
            amount_received += sum(tx)

    return amount_received - amount_sent


def get_last_blockchain_value():
    """Returns the last block of the current blockchain."""
    if len(blockchain) < 1:
        return None
    return blockchain[-1]


def verify_transaction(transaction):
    return get_balance(transaction["Sender"]) >= transaction["Amount"]


def add_transaction(recipient, sender=owner, amount=1.0):
    """Adds a transaction to open_transactions if the sender can afford it."""
    transaction = {
        "Sender": sender,
        "Recipient": recipient,
        "Amount": amount
    }
    if verify_transaction(transaction):
        open_transactions.append(transaction)
        participants.add(sender)
        participants.add(recipient)
        return True
    return False


def mine_block():
    global open_transactions
    last_block = blockchain[-1]
    hashed_block = hash_block(last_block)
    reward_transaction = {
        "Sender": "Mining",
        "Recipient": owner,
        "Amount": MINING_REWARD
    }
    copied_transactions = open_transactions[:]
    copied_transactions.append(reward_transaction)
    block = {
        "Previous Hash": hashed_block,
        "Index": len(blockchain),
        "Transactions": copied_transactions
    }
    blockchain.append(block)
    open_transactions = []
    return True


def get_transaction_value():
    tx_recipient = input("Enter the recipient of transaction: ")
    tx_amount = float(input("Your transaction amount please: "))
    return tx_recipient, tx_amount


def get_user_choice():
    return input("Your choice: ")


def print_blockchain_elements():
    for block in blockchain:
        print("Outputting block...")
        print(block)
    print(len(blockchain) * 20 * '-')


def verify_chain():
    for index, block in enumerate(blockchain):
        if index == 0:
            continue
        if block["Previous Hash"] != hash_block(blockchain[index - 1]):
            return False
    return True


waiting_for_input = True

while waiting_for_input:
    print("Please choose")
    print("1. Add a new transaction value")
    print("2. Mine block")
    print("3. Output the blockchain blocks")
    print("4. Output participants")
    print("5. Show balance")
    print("h. Manipulate the chain")
    print("q. Quit")
    user_choice = get_user_choice()

    if user_choice == "1":
        recipient, amount = get_transaction_value()
        if add_transaction(recipient, amount=amount):
            print("Transaction added!")
        else:
            print("Transaction failed: insufficient funds.")
        print(open_transactions)

    elif user_choice == "2":
        if mine_block():
            print("Block mined!")

    elif user_choice == "3":
        print_blockchain_elements()

    elif user_choice == "4":
        print(participants)

    elif user_choice == "5":
        print("Balance of {}: {:6.2f}".format(owner, get_balance(owner)))

    elif user_choice == "h":
        if len(blockchain) >= 1:
            blockchain[0] = {
                "Previous Hash": "",
                "Index": 0,
                "Transactions": [{"Sender": "Chris", "Recipient": "Max", "Amount": 100}]
            }

    elif user_choice == "q":
        waiting_for_input = False

    else:
        print("Input was invalid, please pick a value from the list!")

    if not verify_chain():
        print_blockchain_elements()
        print("Invalid blockchain!")
        break
    print("Balance of {}: {:6.2f}".format("MAX",get_balance("MAX")))
else:
    print("User left!")

print("Done")