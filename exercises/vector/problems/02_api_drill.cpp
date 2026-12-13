// 02_api_drill — fill in every TODO, then make the asserts pass.

#include <algorithm>
#include <cassert>
#include <compare>
#include <cstddef>
#include <iterator>
#include <type_traits>
#include <utility>
#include <vector>

int main() {
    // Constructors.
    std::vector<int> v; // TODO: initialize with {1, 2, 3}
    assert(v == std::vector<int>({1, 2, 3}));

    std::vector<int> count; // TODO: construct 4 zero-initialized ints
    assert(count.size() == 4);
    for (int x : count) assert(x == 0);

    std::vector<int> filled; // TODO: construct 3 copies of 7
    assert(filled == std::vector<int>({7, 7, 7}));

    // Capacity and access.
    v.reserve(10);
    assert(v.capacity() >= 10);
    assert(v.size() == 3);
    assert(v.at(1) == 2);
    assert(v[0] == 1);
    assert(v.front() == 1);
    assert(v.back() == 3);
    assert(v.data() == &v[0]);

    // Iterators.
    assert(*v.begin() == 1);
    assert(*(v.end() - 1) == 3);
    assert(*v.cbegin() == 1);
    assert(*(v.cend() - 1) == 3);
    assert(*v.rbegin() == 3);
    assert(*(v.rend() - 1) == 1);
    assert(*v.crbegin() == 3);
    assert(*(v.crend() - 1) == 1);

    // Modifiers.
    // TODO: push_back 4 and emplace_back 5
    assert(v == std::vector<int>({1, 2, 3, 4, 5}));

    // TODO: insert 0 at the front
    assert(v.front() == 0);

    // TODO: insert 2 copies of 9 after the first element
    assert(v[1] == 9 && v[2] == 9);

    // TODO: erase the first element
    assert(v.front() == 9);

    // TODO: erase the range [begin+1, begin+3)
    assert(v.size() == 4);

    // TODO: pop_back
    assert(v.back() == 4);

    // TODO: resize to 6; new ints must be 0
    assert(v.size() == 6 && v[5] == 0);

    // TODO: clear
    assert(v.empty());

    // Assignment / assign / swap.
    std::vector<int> a; // TODO: assign {1, 2, 3}
    assert(a == std::vector<int>({1, 2, 3}));

    std::vector<int> b; // TODO: assign 3 copies of 5
    assert(b == std::vector<int>({5, 5, 5}));

    std::vector<int> c; // TODO: assign from a's range
    assert(c == a);

    std::vector<int> d{4, 5}; // TODO: swap with a
    assert(a == std::vector<int>({4, 5}));
    assert(d == std::vector<int>({1, 2, 3}));

    // Comparison.
    assert(a == std::vector<int>({4, 5}));
    assert(a != d);
    assert(a < d);
    assert(a <= d);
    assert(d > a);
    assert(d >= a);
    assert((a <=> d) < 0);

    // Non-member helpers.
    std::vector<int> e{1, 9, 2, 9, 3}; // TODO: erase all 9s
    assert(e == std::vector<int>({1, 2, 3}));
    // TODO: erase_if odd values
    assert(e == std::vector<int>({2}));

    // Types.
    static_assert(std::is_same_v<std::vector<int>::value_type, int>);
    static_assert(std::is_same_v<decltype(a.size()), std::vector<int>::size_type>);
    static_assert(std::is_same_v<decltype(a[0]), int&>);
    static_assert(std::is_same_v<decltype(a.at(0)), int&>);

    return 0;
}
