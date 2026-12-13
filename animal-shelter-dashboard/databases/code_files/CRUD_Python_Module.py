from pymongo import MongoClient
from bson.objectid import ObjectId


class AnimalShelter:
    """Database operations for animal shelter records."""

    # These are the fields users can add or edit.
    EDITABLE_FIELDS = {
        "animal_type",
        "animal_id",  # Allow users to add an animal ID.
        "name",
        "breed",
        "color",
        "sex_upon_outcome",
        "age_upon_outcome",
        "age_upon_outcome_in_weeks",
        "outcome_type",
        "outcome_subtype",
        "date_of_birth",
        "datetime",
        "monthyear",
        "location_lat",
        "location_long",
    }

    # These fields are required when adding an animal.
    REQUIRED_FIELDS = {
        "animal_type",
        "breed",
        "sex_upon_outcome",
    }

    def __init__(self, username=None, password=None):
        # Set the MongoDB connection details.
        host = "localhost"
        port = 27017
        database_name = "aac"
        collection_name = "animals"

        # Connect to MongoDB and stop waiting after five seconds if unavailable.
        self.client = MongoClient(
            f"mongodb://{host}:{port}",
            serverSelectionTimeoutMS=5000
        )

        self.database = self.client[database_name]
        self.collection = self.database[collection_name]

    def validate_animal_data(self, data, require_all=True):
        """Check the animal information before saving it."""

        # Make sure the input is a dictionary.
        if not isinstance(data, dict):
            return False, "Animal information must be entered as a form."

        # Make sure the form is not empty.
        if not data:
            return False, "Please enter animal information."

        # Do not allow fields outside the management form.
        unknown_fields = set(data) - self.EDITABLE_FIELDS
        if unknown_fields:
            return False, "The form contains fields that cannot be changed."

        # Check that all required fields are filled in.
        if require_all:
            missing_fields = [
                field for field in self.REQUIRED_FIELDS
                if not str(data.get(field, "")).strip()
            ]

            if missing_fields:
                return False, "Please complete all required fields."

        # Check that text fields contain text.
        text_fields = {
            "animal_type", "animal_id", "name", "breed", "color",
            "sex_upon_outcome", "age_upon_outcome",
            "outcome_type", "outcome_subtype",
            "date_of_birth", "datetime", "monthyear"
        }

        for field in text_fields:
            if field in data and data[field] is not None:
                if not isinstance(data[field], str):
                    return False, f"{field} must contain text."

        # Make sure age and coordinate values can be converted to numbers.
        number_fields = {
            "age_upon_outcome_in_weeks",
            "location_lat",
            "location_long"
        }

        for field in number_fields:
            if field in data and data[field] not in ("", None):
                try:
                    float(data[field])
                except (TypeError, ValueError):
                    return False, f"{field} must be a number."

        return True, "Animal information is valid."

    def convert_age_to_weeks(self, age):
        """Convert an age description into approximate weeks."""

        if not isinstance(age, str):
            raise ValueError("Age must be entered as text.")

        parts = age.strip().lower().split()

        if len(parts) != 2:
            raise ValueError(
                "Enter age as a number followed by days, weeks, months, or years."
            )

        amount = float(parts[0])
        unit = parts[1].rstrip("s")

        # Use these conversion values to calculate an animal's age in weeks.
        conversions = {
            "day": 1 / 7,
            "week": 1,
            "month": 365.25 / 12 / 7,
            "year": 365.25 / 7
        }

        if amount < 0 or unit not in conversions:
            raise ValueError("Invalid age.")

        return amount * conversions[unit]

    def create(self, data):
        """Add one new animal record."""

        try:
            # Check the information before inserting it.
            valid, message = self.validate_animal_data(
                data, require_all=True
            )

            if not valid:
                print("Validation error:", message)
                return False

            # Convert number fields before saving them.
            animal = dict(data)

            for field in (
                "age_upon_outcome_in_weeks",
                "location_lat",
                "location_long"
            ):
                if field in animal and animal[field] not in ("", None):
                    animal[field] = float(animal[field])

            # Insert the new animal into MongoDB.
            result = self.collection.insert_one(animal)

            # Return True if MongoDB confirms the insertion.
            return result.acknowledged

        except Exception as e:
            print("Error creating document:", e)
            return False

    def read(self, query, projection=None):
        """Return records that match the query."""

        try:
            # Make sure the query is a dictionary.
            if not isinstance(query, dict):
                print("Read error: query must be a dictionary.")
                return []

            # Use projection if specific fields are requested.
            if projection is not None:
                if not isinstance(projection, dict):
                    print("Read error: projection must be a dictionary.")
                    return []

                cursor = self.collection.find(query, projection)

            else:
                cursor = self.collection.find(query)

            # Return the matching records as a list.
            return list(cursor)

        except Exception as e:
            print("Error reading documents:", e)
            return []

    
    def read_page(self, query, page=1, page_size=10, sort_field="_id"):
        """Return one page of matching animal records."""
        
        # Check that the page number and page size are valid.
        if not isinstance(query, dict):
            raise ValueError("Query must be a dictionary.")

        if not isinstance(page, int) or isinstance(page, bool) or page < 1:
            raise ValueError("Page must be a positive integer.")

        if not isinstance(page_size, int) or isinstance(page_size, bool) or page_size < 1:
            raise ValueError("Page size must be a positive integer.")
        
        # Sort the records and retrieve only the records needed for this page.
        cursor = (
            self.collection.find(query)
            .sort(sort_field, 1)
            # Skip the records from previous pages.
            .skip((page - 1) * page_size)
            .limit(page_size)
        )
        
        # Return the records for the current page.
        return list(cursor)

    # NEW: Count records matching the current query.
    def count_records(self, query):
        """Return the number of matching animal records."""

        try:
            if not isinstance(query, dict):
                print("Count error: query must be a dictionary.")
                return 0

            return self.collection.count_documents(query)

        except Exception as e:
            print("Error counting records:", e)
            return 0

    def update(self, query, new_values):
        """Update one animal record."""

        try:
            # Make sure a specific animal was selected.
            if not isinstance(query, dict) or not query:
                print("Update error: select a specific animal first.")
                return 0

            # Check the information before updating.
            valid, message = self.validate_animal_data(
                new_values, require_all=False
            )

            if not valid:
                print("Validation error:", message)
                return 0

            # Do not allow the record ID to be changed.
            if "_id" in new_values:
                print("Update error: the record ID cannot be changed.")
                return 0

            values = dict(new_values)

            # Convert number fields before saving them.
            for field in (
                "age_upon_outcome_in_weeks",
                "location_lat",
                "location_long"
            ):
                if field in values and values[field] not in ("", None):
                    values[field] = float(values[field])

            # Update the selected animal in MongoDB.
            result = self.collection.update_one(
                query,
                {"$set": values}
            )

            # Return the number of records that changed.
            return result.modified_count

        except Exception as e:
            print("Error updating document:", e)
            return 0

    def update_with_result(self, query, new_values):
        """Return information about the update operation."""

        try:
            # Make sure a specific animal was selected.
            if not isinstance(query, dict) or not query:
                return {
                    "success": False,
                    "matched_count": 0,
                    "modified_count": 0,
                    "message": "Select an animal before updating."
                }

            # Check the updated information.
            valid, message = self.validate_animal_data(
                new_values, require_all=False
            )

            if not valid:
                return {
                    "success": False,
                    "matched_count": 0,
                    "modified_count": 0,
                    "message": message
                }

            # Keep the MongoDB record ID unchanged.
            if "_id" in new_values:
                return {
                    "success": False,
                    "matched_count": 0,
                    "modified_count": 0,
                    "message": "The record ID cannot be changed."
                }

            values = dict(new_values)

            # Convert number fields before saving them.
            for field in (
                "age_upon_outcome_in_weeks",
                "location_lat",
                "location_long"
            ):
                if field in values and values[field] not in ("", None):
                    values[field] = float(values[field])

            # Update the selected animal.
            result = self.collection.update_one(
                query,
                {"$set": values}
            )

            # Return both matching and changed record counts.
            return {
                "success": result.matched_count == 1,
                "matched_count": result.matched_count,
                "modified_count": result.modified_count,
                "message": (
                    "Animal updated successfully."
                    if result.modified_count == 1
                    else "Animal was found, but no values changed."
                    if result.matched_count == 1
                    else "No matching animal was found."
                )
            }

        except Exception as e:
            print("Error updating document:", e)

            return {
                "success": False,
                "matched_count": 0,
                "modified_count": 0,
                "message": "The animal could not be updated."
            }

    def delete(self, query):
        """Delete one animal record."""

        try:
            # Make sure a specific animal was selected.
            if not isinstance(query, dict) or not query:
                print("Delete error: select a specific animal first.")
                return 0

            # Delete one matching animal.
            result = self.collection.delete_one(query)

            # Return the number of deleted records.
            return result.deleted_count

        except Exception as e:
            print("Error deleting document:", e)
            return 0

    def close(self):
        """Close the MongoDB connection."""

        # Close the connection when it is no longer needed.
        self.client.close()
        