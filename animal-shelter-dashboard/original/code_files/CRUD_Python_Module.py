# Example Python Code to Insert a Document 

from pymongo import MongoClient 
from bson.objectid import ObjectId 

class AnimalShelter(object): 
    """ CRUD operations for Animal collection in MongoDB """ 

    def __init__(self, username, password): 
        # Initializing the MongoClient. This helps to access the MongoDB 
        # databases and collections. This is hard-wired to use the aac 
        # database, the animals collection, and the aac user. 
        # 
        # You must edit the password below for your environment. 
        # 
        # Connection Variables 
        # 
        HOST = 'localhost' 
        PORT = 27017 
        DB = 'aac' 
        COL = 'animals' 
        # 
        # Initialize Connection 
        # 
        # self.client = MongoClient('mongodb://%s:%s@%s:%d' % (username,password,HOST,PORT))
        self.client = MongoClient('mongodb://localhost:27017')
        self.database = self.client['%s' % (DB)] 
        self.collection = self.database['%s' % (COL)] 

    # Create a method to return the next available record number for use in the create method
            
    # Complete this create method to implement the C in CRUD. 
    def create(self, data):
        try:
            # Check if data was provided
            if data is not None:
                # Insert the document into the collection
                self.collection.insert_one(data)
                # Return True if the insert was successful
                return True
            else:
                # Return False if there is no data
                return False

        except Exception as e:
            # Print the error if something goes wrong
            print("Error creating document:", e)
            return False
        

    # Create method to implement the R in CRUD.
    def read(self, query):
        try:
            # Find all matching documents
            cursor = self.collection.find(query)
            # Return the results as a list
            return list(cursor)

        except Exception as e:
            # Print the error if something goes wrong
            print("Error reading documents:", e)
            # Return an empty list if the query fails
            return []
        
    # Update method to implement the U in CRUD.
    def update(self, query, new_values):
        try:
            # Find the document and update it
            result = self.collection.update_one(query, {"$set": new_values})

            # Return how many documents were updated
            return result.modified_count

        except Exception as e:
            # Print the error if the update fails
            print("Error updating document:", e)

            # Return 0 if nothing was updated
            return 0


    # Delete method to implement the D in CRUD.
    def delete(self, query):
        try:
            # Find the document and delete it
            result = self.collection.delete_one(query)

            # Return how many documents were deleted
            return result.deleted_count

        except Exception as e:
            # Print the error if the delete fails
            print("Error deleting document:", e)

            # Return 0 if nothing was deleted
            return 0