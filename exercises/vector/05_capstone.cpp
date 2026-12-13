// 05_capstone — small vector-based statistics pipeline (exercise).
// Fill in every TODO and make the asserts pass.

#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstddef>
#include <functional>
#include <istream>
#include <numeric>
#include <sstream>
#include <vector>

struct Stats {
    std::size_t count = 0;
    int sum = 0;
    int min = 0;
    int max = 0;
    double mean = 0.0;
};

std::vector<int> read_scores(std::istream& in) {
    // TODO: read integers with >> and push them into a vector.
    (void)in;
    return {};
}

Stats compute_stats(const std::vector<int>& v) {
    // TODO: compute count, sum, min, max, mean.
    (void)v;
    return {};
}

void normalize(std::vector<int>& v) {
    // TODO: subtract the minimum from every element.
    (void)v;
}

void remove_above(std::vector<int>& v, int limit) {
    // TODO: remove every value greater than limit.
    (void)v;
    (void)limit;
}

std::vector<int> top_k(std::vector<int> v, std::size_t k) {
    // TODO: sort descending, keep the first k, return the result.
    (void)v;
    (void)k;
    return {};
}

std::vector<int> unique_sorted(const std::vector<int>& v) {
    // TODO: copy, sort, unique, and return.
    (void)v;
    return {};
}

void reserve_and_fill(std::vector<int>& out, const std::vector<int>& input) {
    // TODO: reserve enough space, then append input.
    (void)out;
    (void)input;
}

int main() {
    std::istringstream input("4 8 6 8 2");
    auto scores = read_scores(input);
    assert(scores == std::vector<int>({4, 8, 6, 8, 2}));

    auto s = compute_stats(scores);
    assert(s.count == 5);
    assert(s.sum == 28);
    assert(s.min == 2);
    assert(s.max == 8);
    assert(std::abs(s.mean - 5.6) < 1e-9);

    normalize(scores);
    assert(scores == std::vector<int>({2, 6, 4, 6, 0}));

    remove_above(scores, 4);
    assert(scores == std::vector<int>({2, 4, 0}));

    auto top = top_k({1, 5, 3, 4, 2}, 3);
    assert(top == std::vector<int>({5, 4, 3}));

    auto unique = unique_sorted({3, 1, 3, 2, 1});
    assert(unique == std::vector<int>({1, 2, 3}));

    std::vector<int> combined{9};
    reserve_and_fill(combined, {1, 2});
    assert(combined == std::vector<int>({9, 1, 2}));
    assert(combined.capacity() >= 3);

    return 0;
}
