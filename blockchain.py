from functools import reduce
import hashlib as hl
import json
from collections import OrderedDict
from webbrowser import open_new_tab

from hash_util import hash_block
import pickle

MINING_REWARD = 10

genesis_block = {
    "Previous Hash": "",
    "Index": 0,
    "Transactions": [],
    "Proof":100
}
blockchain = [genesis_block]
open_transactions = []
owner = "MAX"
participants = {"MAX"}

def load_data():
    with open("blockchain.p", mode="rb") as file:
        file_content = pickle.loads(file.read())
        print(file_content)
        global blockchain
        global open_transactions
        blockchain = file_content["Chain"]
        open_transactions = file_content["OT"]
        # blockchain = [{"Previous Hash":block["Previous Hash"],"Index":block["Index"],"Proof":block["Proof"], "Transactions":[OrderedDict([('Sender',tx["Sender"]),("Recipient",tx["recipient"]),("Amount",tx["amount"])])for tx in block["Transactions"]]} for block in blockchain]
        # open_transactions = [[OrderedDict([('Sender',tx["Sender"]),("Recipient",tx["recipient"]),("Amount",tx["amount"])])for tx in block["Transactions"]] for block in blockchain]


load_data()

def save_data():
    with open("blockchain.p", mode="wb") as file:
        # file.write(json.dumps(blockchain))
        # file.write("\n")
        # file.write(json.dumps(open_transactions))
        save_data = {
            "Chain":blockchain,
            "OT":open_transactions
        }
        file.write(pickle.dumps(save_data))

def valid_proof(transactions, last_hash, proof):
    guess = (str(transactions) + str(last_hash) + str(proof)).encode()
    guess_hash = hl.sha256(guess).hexdigest()
    print(guess_hash)
    return guess_hash[0:2] == "00"

def proof_of_work():
    last_block = blockchain[-1]
    last_hash = hash_block(last_block)
    proof = 0
    while not valid_proof(open_transactions, last_hash, proof):
        proof += 1
    return proof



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
    print(tx_sender)
    amount_sent = reduce(lambda tx_sum, tx_amt: tx_sum + tx_amt[0] if len(tx_amt) > 0 else 0, tx_sender, 0)


    # Amounts received: confirmed blocks only
    tx_recipient = [
        [
            tx["Amount"]
            for tx in block["Transactions"]
            if tx["Recipient"] == participant
        ]
        for block in blockchain
    ]

    amount_received = reduce(lambda tx_sum, tx_amt: tx_sum + tx_amt[0] if len(tx_amt) > 0 else 0, tx_recipient, 0)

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
    transaction = OrderedDict([('Sender',sender),("Recipient",recipient),("Amount",amount)])
    if verify_transaction(transaction):
        open_transactions.append(transaction)
        participants.add(sender)
        participants.add(recipient)
        save_data()
        return True
    return False


def mine_block():
    global open_transactions
    last_block = blockchain[-1]
    hashed_block = hash_block(last_block)
    proof = proof_of_work()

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
        "Transactions": copied_transactions,
        "Proof":proof
    }
    blockchain.append(block)
    save_data()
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
        if not valid_proof(block["Transactions"][:-1], block["Previous Hash"],block["Proof"]):
            print("Proof of work is invalid")
            return False
    return True

def verify_transactions():
    return all([verify_transaction(tx) for tx in open_transactions])

waiting_for_input = True

while waiting_for_input:
    print("Please choose")
    print("1. Add a new transaction value")
    print("2. Mine block")
    print("3. Output the blockchain blocks")
    print("4. Output participants")
    print("5. Check Transaction Validity")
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
            open_transactions = []
            save_data()

    elif user_choice == "3":
        print_blockchain_elements()

    elif user_choice == "4":
        print(participants)

    elif user_choice == "5":
        verify_transactions()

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