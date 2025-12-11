/**
 * Sorts the input vector in ascending order using Bubble Sort.
 * Bubble Sort repeatedly steps through the list, compares adjacent
 * pairs and swaps them when they are in the wrong order. It runs
 * in O(n^2) time and is best suited for tiny inputs or educational
 * purposes. The function mutates the input vector in place.
 *
 * @tparam T Type that supports comparison via the `<` operator.
 * @param data Vector of values to be sorted in ascending order.
 */
void bubbleSort(std::vector<int>& data) {
     bool swapped = true;
     std::size_t n = data.size();
     while (swapped) {
         swapped = false;
         for (std::size_t i = 1; i < n; ++i) {
             if (data[i - 1] > data[i]) {
                 std::swap(data[i - 1], data[i]);
                 swapped = true;
             }
         }
         if (n > 0) {
             --n;  // Largest element is bubbled to the end on each pass.
         }
     }
 }