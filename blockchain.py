# Initializing our blockchain list

blockchain = []

def get_last_blockchain_value():
    """ Returns the last value of the current blockchain. """
    if len(blockchain) < 1:
        return None
    return blockchain[-1]

def verify_transactions(transaction):
    sender_balance = get_balance(transaction["Sender"])
    return sender_balance >= transaction["Amount"]

def add_transaction(recipient, sender=owner, amount=1.0):
    """ Append the new value as well as the last blockchain value to the blockchain"""
    """ 
        Arguments:
        Transaction amount, the last blockchain value (default=[1])
    """
    transaction = {
        "Sender":sender,
        "Recipient":recipient,
        "Amount":amount
    }
    if verify_transactions(transaction):
        open_transactions.append(transaction)
        participants.add(sender)
        participants.add(recipient)
        return True
    return False

def mine_block():
    last_block = blockchain[-1]
    hashed_block = hash_block(last_block)
    reward_transaction = {
        "Sender":"Mining",
        "Recipient":owner,
        "Amount":MINING_REWARD
    }
    copied_transactions = open_transactions[:]
    copied_transactions.append(reward_transaction)
    block = {
        "Previous Hash":hashed_block,
        "Index":len(blockchain),
        "Transactions":copied_transactions
    }
    blockchain.append(block)
    return True

def get_transaction_value():
    """ Returns the input of the user. """
    user_input = float(input("Your transaction amount please: "))
    return user_input

def get_user_choice():
    user_input = input("Your choice: ")
    return user_input

def print_blockchain_elements():
    for block in blockchain:
        print("Outputting block...")
        print(block)
    else:
        print(len(blockchain) * 20 * '-')

tx_amount = get_transaction_value()
add_transaction(tx_amount)

def verify_chain():
    block_index = 0
    is_valid = True
    for block in blockchain:
        if  block_index == 0:
            block_index += 1
            continue
        elif block[0] == blockchain[block_index - 1]:
            is_valid = True
        else:
            is_valid = False
            break
        block_index += 1
    return is_valid

waiting_for_input = True

while waiting_for_input:
    print("Please choose")
    print("1. Add a new transaction value")
    print("2. Output the blockchain blocks")
    print("h. Manipulate the chain")
    print("q. Quit")
    user_choice = get_user_choice()

    if user_choice == "1":
        tx_amount = get_transaction_value()
        add_transaction(tx_amount, get_last_blockchain_value())

    elif user_choice == "2":
        print_blockchain_elements()

    elif user_choice == "h":
        if len(blockchain) >= 1:
            blockchain[0] = [2]

    elif user_choice == "q":
        waiting_for_input = False

    else:
        print("Input was invalid, please pick a value from the list!")

    if not verify_chain():
        print("Invalid blockchain!")
        break
else:
    print("User left!")

print("Done")
