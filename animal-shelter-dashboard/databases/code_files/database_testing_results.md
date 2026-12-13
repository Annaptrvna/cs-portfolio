# CS 499 - Database Enhancement Testing

## Enhancement

I created a compound index in MongoDB called `rescue_filter_pagination_idx` to improve the performance of the database queries used by the dashboard.

## Dashboard Testing

After creating the index, I opened the dashboard again to make sure everything was still working correctly.

- The dashboard opened without any problems.
- The layout looked the same as before.
- I tested the Water Rescue filter.
- I tested the Mountain or Wilderness Rescue filter.
- I tested the Disaster or Individual Tracking filter.
- Pagination continued to work correctly.
- No errors appeared during testing.

## Performance Testing

I used MongoDB execution statistics to compare the Water Rescue query before and after creating the index.

- Before creating the index, MongoDB examined 4,224 documents.
- After creating the index, it examined only 10 documents.
- The number of index keys examined decreased from 4,224 to 28.
- The execution time decreased from 39 ms to 11 ms in this test.

## Conclusion

The test results show that the new compound index improved query performance. I also confirmed that the dashboard continued to work as expected and that all three rescue filters and pagination were still functioning correctly.

## Index Storage and Trade-offs

I also checked the storage used by the indexes in MongoDB.

- The original `_id_` index uses 221,184 bytes.
- The new compound index uses 315,392 bytes.
- The total index storage is 536,576 bytes.

The compound index requires additional storage, and MongoDB must maintain it when records are inserted, updated, or deleted. However, the performance test showed a significant reduction in the number of documents and index keys examined. This is a trade-off between query performance and additional storage and maintenance costs.

