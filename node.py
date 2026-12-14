class Node:
    def __init__(self):
        self.blockchain = []

    def get_transaction_value(self):
        tx_recipient = input("Enter the recipient of transaction: ")
        tx_amount = float(input("Your transaction amount please: "))
        return tx_recipient, tx_amount

    def get_user_choice(self):
        return input("Your choice: ")

    def print_blockchain_elements(self):
        for block in self.blockchain:
            print("Outputting block...")
            print(block)
        print(len(self.blockchain) * 20 * '-')

    def listen_for_input(self):
        waiting_for_input = True

        while waiting_for_input:
            print("Please choose")
            print("1. Add a new transaction value")
            print("2. Mine block")
            print("3. Output the blockchain blocks")
            print("4. Check Transaction Validity")
            print("q. Quit")
            user_choice = self.get_user_choice()

            if user_choice == "1":
                tx_data = self.get_transaction_value()
                recipient, amount = tx_data
                if self.add_transaction(recipient, amount=amount):
                    print("Transaction added!")
                else:
                    print("Transaction failed: insufficient funds.")
                print(open_transactions)

            elif user_choice == "2":
                if mine_block():
                    open_transactions = []
                    save_data()

            elif user_choice == "3":
                self.print_blockchain_elements()

            elif user_choice == "4":
                verifier = Verification()
                if verifier.verify_transactions(open_transactions, get_balance):
                    print("All transactions are valid")
                else:
                    print("There are invalid transactions")

            elif user_choice == "q":
                waiting_for_input = False

            else:
                print("Input was invalid, please pick a value from the list!")
            verifier = Verification()
            if not verifier.verify_chain(blockchain):
                self.print_blockchain_elements()
                print("Invalid blockchain!")
                break
            print("Balance of {}: {:6.2f}".format("MAX", get_balance("MAX")))
        else:
            print("User left!")

    print("Done")