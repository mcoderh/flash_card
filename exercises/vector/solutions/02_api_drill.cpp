// 02_api_drill — use every major std::vector API at least once.
//
// Fill in the TODO blocks. The asserts are the specification.

#include <algorithm>
#include <cassert>
#include <compare>
#include <cstddef>
#include <iterator>
#include <type_traits>
#include <utility>
#include <vector>

int main() {
    // Construct: default, count, count+value, range, copy, move, allocator-aware.
    std::vector<int> empty;
    assert(empty.empty());

    std::vector<int> count(4);
    assert(count.size() == 4);
    for (int x : count) assert(x == 0);

    std::vector<int> filled(3, 7);
    assert(filled == std::vector<int>({7, 7, 7}));

    int raw[]{4, 5, 6};
    std::vector<int> range(std::begin(raw), std::end(raw));
    assert(range == std::vector<int>({4, 5, 6}));

    std::vector<int> copied(range);
    std::vector<int> moved(std::move(copied));
    assert(moved == std::vector<int>({4, 5, 6}));

    std::vector<int> alloc(3, 9, std::allocator<int>{});
    assert(alloc == std::vector<int>({9, 9, 9}));

    // Assignment: copy, move, initializer-list.
    std::vector<int> assigned;
    assigned = range;
    assert(assigned == range);
    std::vector<int> moved_assigned;
    moved_assigned = std::move(assigned);
    std::vector<int> ilist_assigned;
    ilist_assigned = {7, 8};
    assert(ilist_assigned == std::vector<int>({7, 8}));

    // assign: count, range, initializer-list.
    std::vector<int> a;
    a.assign(3, 5);
    assert(a == std::vector<int>({5, 5, 5}));
    int raw2[]{9, 10};
    a.assign(std::begin(raw2), std::end(raw2));
    assert(a == std::vector<int>({9, 10}));
    a.assign({1, 2, 3});
    assert(a == std::vector<int>({1, 2, 3}));
    auto allocator = a.get_allocator();
    (void)allocator;

    // Access.
    assert(a.at(1) == 2);
    assert(a[0] == 1);
    assert(a.front() == 1);
    assert(a.back() == 3);
    assert(a.data() == &a[0]);

    // Iterators, including const and reverse forms.
    assert(*a.begin() == 1);
    assert(*(a.end() - 1) == 3);
    assert(*a.cbegin() == 1);
    assert(*(a.cend() - 1) == 3);
    assert(*a.rbegin() == 3);
    assert(*(a.rend() - 1) == 1);
    assert(*a.crbegin() == 3);
    assert(*(a.crend() - 1) == 1);

    // Capacity.
    assert(!a.empty());
    assert(a.size() == 3);
    assert(a.max_size() >= a.size());
    a.reserve(10);
    assert(a.capacity() >= 10);
    assert(a.size() == 3);
    a.shrink_to_fit();
    assert(a.size() == 3);

    // Modifiers.
    a.clear();
    assert(a.empty());

    a.push_back(1);
    a.emplace_back(2);
    assert(a == std::vector<int>({1, 2}));

    a.insert(a.begin(), 0);
    assert(a == std::vector<int>({0, 1, 2}));

    a.insert(a.begin() + 1, 2, 9);
    assert(a == std::vector<int>({0, 9, 9, 1, 2}));

    int more[]{3, 4};
    a.insert(a.end(), std::begin(more), std::end(more));
    assert(a == std::vector<int>({0, 9, 9, 1, 2, 3, 4}));

    a.insert(a.begin(), {8, 7});
    assert(a == std::vector<int>({8, 7, 0, 9, 9, 1, 2, 3, 4}));

    a.emplace(a.begin() + 2, 6);
    assert(a == std::vector<int>({8, 7, 6, 0, 9, 9, 1, 2, 3, 4}));

    a.erase(a.begin());
    assert(a == std::vector<int>({7, 6, 0, 9, 9, 1, 2, 3, 4}));

    a.erase(a.begin() + 1, a.begin() + 3);
    assert(a == std::vector<int>({7, 9, 9, 1, 2, 3, 4}));

    a.pop_back();
    assert(a == std::vector<int>({7, 9, 9, 1, 2, 3}));

    a.resize(8);
    assert(a.size() == 8);
    assert(a[6] == 0 && a[7] == 0);

    a.resize(4);
    assert(a == std::vector<int>({7, 9, 9, 1}));

    std::vector<int> other{4, 5};
    a.swap(other);
    assert(a == std::vector<int>({4, 5}));
    assert(other == std::vector<int>({7, 9, 9, 1}));

    // Comparison.
    assert(a == std::vector<int>({4, 5}));
    assert(a != other);
    assert(a < other);
    assert(a <= other);
    assert(other > a);
    assert(other >= a);
    assert((a <=> other) < 0);

    // Non-member helpers.
    std::swap(a, other);
    assert(a == std::vector<int>({7, 9, 9, 1}));
    std::erase(a, 9);
    assert(a == std::vector<int>({7, 1}));
    std::erase_if(a, [](int x) { return x == 7; });
    assert(a == std::vector<int>({1}));

    // Types.
    static_assert(std::is_same_v<std::vector<int>::value_type, int>);
    static_assert(std::is_same_v<decltype(a.size()), std::vector<int>::size_type>);
    static_assert(std::is_same_v<decltype(a[0]), int&>);
    static_assert(std::is_same_v<decltype(a.at(0)), int&>);

    return 0;
}
