// A small collection of classic sorting algorithms.
#include <functional>
#include <vector>
#include <utility>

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
template <typename T>
void bubbleSort(std::vector<T>& data) {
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

/**
 * Sorts the input vector in ascending order using Insertion Sort.
 * Insertion Sort builds the final sorted array one item at a time by
 * shifting larger elements to the right to create space for the current
 * element. It performs well on small or nearly-sorted datasets with
 * O(n^2) worst-case time but O(n) best-case time when data is already sorted.
 *
 * @tparam T Type that supports comparison via the `<` operator.
 * @param data Vector of values to be sorted in ascending order.
 */
template <typename T>
void insertionSort(std::vector<T>& data) {
    for (std::size_t i = 1; i < data.size(); ++i) {
        T key = data[i];
        std::size_t j = i;
        while (j > 0 && data[j - 1] > key) {
            data[j] = data[j - 1];
            --j;
        }
        data[j] = key;
    }
}

/**
 * Sorts the input vector in ascending order using Quick Sort.
 * Quick Sort uses a divide-and-conquer strategy: it selects a pivot,
 * partitions the array into elements less than and greater than the pivot,
 * and recursively sorts the partitions. Average time is O(n log n),
 * but worst-case is O(n^2) when poor pivots are consistently chosen.
 * This implementation picks the middle element as pivot to reduce
 * the chance of worst-case behavior on partially sorted inputs.
 *
 * @tparam T Type that supports comparison via the `<` operator.
 * @param data Vector of values to be sorted in ascending order.
 */
template <typename T>
void quickSort(std::vector<T>& data) {
    if (data.size() < 2) {
        return;
    }

    auto partition = [](std::vector<T>& arr, std::size_t low, std::size_t high) -> std::size_t {
        std::size_t pivot_index = low + (high - low) / 2;
        T pivot = arr[pivot_index];
        std::size_t i = low;
        std::size_t j = high;

        while (i <= j) {
            while (arr[i] < pivot) {
                ++i;
            }
            while (arr[j] > pivot) {
                if (j == 0) {
                    break;  // Prevent underflow when j is size_t.
                }
                --j;
            }
            if (i <= j) {
                std::swap(arr[i], arr[j]);
                ++i;
                if (j == 0) {
                    break;
                }
                --j;
            }
        }
        return i;
    };

    // Internal recursive helper to avoid exposing recursion in the API.
    std::function<void(std::size_t, std::size_t)> quickSortImpl =
        [&](std::size_t low, std::size_t high) {
            if (low >= high) {
                return;
            }
            std::size_t index = partition(data, low, high);
            if (index > 0) {
                quickSortImpl(low, index - 1);
            }
            quickSortImpl(index, high);
        };

    quickSortImpl(0, data.size() - 1);
}

// Explicit instantiation for common types. Users can instantiate with others.
template void bubbleSort<int>(std::vector<int>&);
template void insertionSort<int>(std::vector<int>&);
template void quickSort<int>(std::vector<int>&);

template void bubbleSort<double>(std::vector<double>&);
template void insertionSort<double>(std::vector<double>&);
template void quickSort<double>(std::vector<double>&);
