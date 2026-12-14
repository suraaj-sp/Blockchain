from verification import Verification
from functools import reduce
import hashlib as hl
import json
from collections import OrderedDict
from webbrowser import open_new_tab
from block import Block
from hash_util import hash_block
import pickle
from transactions import Transaction

MINING_REWARD = 10

blockchain = []
open_transactions = []
owner = "MAX"
participants = {"MAX"}

def load_data():
    global blockchain
    global open_transactions
    try:
        with open("blockchain.txt", mode="r") as file:
            file_content = file.readlines()
            blockchain = json.loads(file_content[0])
            updated_blockchain = []
            for block in blockchain:
                converted_tx = [
                    Transaction(tx.sender, tx.recipient, tx.amount)
                    for tx in block["transactions"]
                ]
                updated_block = Block(
                    block.index,
                    block.previous_hash,
                     converted_tx,
                    block.proof,
                )
                updated_blockchain.append(updated_block)
            blockchain = updated_blockchain

            open_transactions = json.loads(file_content[1])
            updated_transactions = [
                Transaction(tx.sender, tx.recipient, tx.amount)
                for tx in open_transactions
            ]
            open_transactions = updated_transactions
    except (IOError, IndexError):
        genesis_block = Block(0, "", [], 100, 0)
        blockchain = [genesis_block]
        open_transactions = []
    finally:
        print("Cleanup!")

load_data()

def save_data():
    try:
        with open("blockchain.txt", mode="w") as file:
            saveable_chain = []
            for block in blockchain:
                saveable_block = block.__dict__.copy()
                saveable_block["transactions"] = [
                    tx.__dict__ for tx in block.transactions
                ]
                saveable_chain.append(saveable_block)
            file.write(json.dumps(saveable_chain))
            file.write("\n")
            saveable_tx = [tx.__dict__ for tx in open_transactions]
            file.write(json.dumps(saveable_tx))
            # save_data = {
            #     "Chain":blockchain,
            #     "OT":open_transactions
            # }
            # file.write(pickle.dumps(save_data))
    except (IOError, IndexError):
        print("Saving failed!")




def proof_of_work():
    last_block = blockchain[-1]
    last_hash = hash_block(last_block)
    proof = 0
    verifier = Verification()
    while not verifier.valid_proof(open_transactions, last_hash, proof):
        proof += 1
    return proof



def get_balance(participant):
    # Amounts sent: confirmed blocks + pending open transactions
    tx_sender = [
        [
            tx.amount for tx in block.transactions if tx.sender == participant
        ]
        for block in blockchain
    ]
    open_tx_sender = [
        tx.amount
        for tx in open_transactions
        if tx.sender == participant
    ]
    tx_sender.append(open_tx_sender)
    print(tx_sender)
    amount_sent = reduce(lambda tx_sum, tx_amt: tx_sum + tx_amt[0] if len(tx_amt) > 0 else 0, tx_sender, 0)


    # Amounts received: confirmed blocks only
    tx_recipient = [
        [
            tx.amount
            for tx in block.transactions
            if tx.recipient == participant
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

def add_transaction(recipient, sender=owner, amount=1.0):
    transaction = Transaction(sender,recipient,amount)
    """Adds a transaction to open_transactions if the sender can afford it."""
    verifier = Verification()
    if verifier.verify_transaction(transaction, get_balance):
        open_transactions.append(transaction)
        save_data()
        return True
    return False


def mine_block():
    global open_transactions
    if not blockchain:
        blockchain.append(Block(0, "", [], 100, 0))
    last_block = blockchain[-1]
    hashed_block = hash_block(last_block)
    proof = proof_of_work()
    reward_transaction = Transaction("MINING",owner,MINING_REWARD)
    copied_transactions = open_transactions[:]
    copied_transactions.append(reward_transaction)
    block = Block(len(blockchain),hashed_block,copied_transactions,proof)
    blockchain.append(block)
    return True







