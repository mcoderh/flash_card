// 04_probe — implementation probe. Assert portable guarantees; print observations.

#include <cassert>
#include <cstddef>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <type_traits>
#include <utility>
#include <vector>

std::vector<std::size_t> growth_sequence() {
    std::vector<int> v;
    std::vector<std::size_t> caps;
    for (int i = 0; i < 20; ++i) {
        const std::size_t before = v.capacity();
        v.push_back(i);
        if (v.capacity() != before) caps.push_back(v.capacity());
    }
    return caps;
}

bool contiguous() {
    std::vector<int> v{1, 2, 3, 4};
    for (std::size_t i = 0; i < v.size(); ++i) {
        if (v.data() + i != &v[i]) return false;
    }
    return true;
}

bool reserve_keeps_pointer() {
    std::vector<int> v;
    v.reserve(100);
    int* p = v.data();
    for (int i = 0; i < 50; ++i) {
        v.push_back(i);
        if (v.data() != p) return false;
    }
    return true;
}

bool move_steals_buffer() {
    std::vector<int> source{1, 2, 3};
    int* old = source.data();
    std::vector<int> moved = std::move(source);
    const bool stole = moved.data() == old;
    source.clear();
    source.push_back(42); // moved-from is valid but unspecified
    return stole;
}

bool vector_bool_proxy() {
    std::vector<bool> bits{true, false};
    static_assert(std::is_same_v<decltype(bits[0]), std::vector<bool>::reference>);
    bool value = bits[0];
    bits[0] = false;
    return bits[0] == false && value == true;
}


bool size_minus_one_wraps() {
    std::vector<int> v;
    const auto n = v.size() - 1;
    return n == std::numeric_limits<std::vector<int>::size_type>::max();
}

bool at_throws() {
    std::vector<int> v{1, 2, 3};
    try {
        (void)v.at(3);
    } catch (const std::out_of_range&) {
        return true;
    }
    return false;
}

struct ThrowingMove {
    static int copies;
    static int moves;
    ThrowingMove() = default;
    ThrowingMove(const ThrowingMove&) { ++copies; }
    ThrowingMove(ThrowingMove&&) noexcept(false) { ++moves; }
};
int ThrowingMove::copies = 0;
int ThrowingMove::moves = 0;

bool reallocation_uses_copy() {
    ThrowingMove::copies = 0;
    ThrowingMove::moves = 0;
    std::vector<ThrowingMove> v;
    v.reserve(1);
    v.emplace_back();
    v.emplace_back(); // reallocation: move_if_noexcept chooses copy
    return ThrowingMove::copies >= 1;
}

int main() {
    const auto caps = growth_sequence();
    assert(!caps.empty());
    assert(caps.back() >= 20);
    std::cout << "capacities:";
    for (auto c : caps) std::cout << ' ' << c;
    std::cout << '\n';

    assert(contiguous());
    const bool stable = reserve_keeps_pointer();
    const bool stole = move_steals_buffer();
    assert(vector_bool_proxy());
    assert(size_minus_one_wraps());
    assert(at_throws());
    assert(reallocation_uses_copy());

    std::cout << "sizeof(vector<int>)=" << sizeof(std::vector<int>) << '\n';
    std::cout << "reserve_keeps_pointer=" << (stable ? "yes" : "no") << '\n';
    std::cout << "move_steals_buffer=" << (stole ? "yes" : "no") << '\n';

    return 0;
}
