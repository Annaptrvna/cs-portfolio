db = db.getSiblingDB("aac");

db.animals.createIndex(
    {
        animal_type: 1,
        sex_upon_outcome: 1,
        breed: 1,
        _id: 1,
        age_upon_outcome_in_weeks: 1
    },
    {
        name: "rescue_filter_pagination_idx"
    }
);