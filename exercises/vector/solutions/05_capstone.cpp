// 05_capstone — small vector-based statistics pipeline.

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
    std::vector<int> scores;
    int x = 0;
    while (in >> x) scores.push_back(x);
    return scores;
}

Stats compute_stats(const std::vector<int>& v) {
    assert(!v.empty());
    Stats s;
    s.count = v.size();
    s.sum = std::accumulate(v.begin(), v.end(), 0);
    s.min = *std::min_element(v.begin(), v.end());
    s.max = *std::max_element(v.begin(), v.end());
    s.mean = static_cast<double>(s.sum) / static_cast<double>(s.count);
    return s;
}

void normalize(std::vector<int>& v) {
    if (v.empty()) return;
    const int low = *std::min_element(v.begin(), v.end());
    for (int& x : v) x -= low;
}

void remove_above(std::vector<int>& v, int limit) {
    std::erase_if(v, [limit](int x) { return x > limit; });
}

std::vector<int> top_k(std::vector<int> v, std::size_t k) {
    std::sort(v.begin(), v.end(), std::greater<int>{});
    if (k < v.size()) v.resize(k);
    return v;
}

std::vector<int> unique_sorted(const std::vector<int>& v) {
    std::vector<int> result = v;
    std::sort(result.begin(), result.end());
    result.erase(std::unique(result.begin(), result.end()), result.end());
    return result;
}

void reserve_and_fill(std::vector<int>& out, const std::vector<int>& input) {
    out.reserve(out.size() + input.size());
    out.insert(out.end(), input.begin(), input.end());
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
