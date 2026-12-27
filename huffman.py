"""Option 1 - Greedy algorithm: Huffman coding.

Idea: readings that happen often get short codes, rare readings get long codes.
Greedy choice: always merge the two groups with the smallest counts.
"""
import heapq


def count_symbols(readings):
    """Count how many times each reading appears. Time O(n)."""
    counts = {}
    for value in readings:
        counts[value] = counts.get(value, 0) + 1
    return counts


def build_tree(counts):
    """Merge the two smallest nodes until one tree is left. Time O(k log k).

    Heap item: (count, order, node). `order` breaks ties so that nodes
    themselves are never compared. A leaf node is ("leaf", symbol) and an
    inner node is ("node", left, right).
    """
    if not counts:
        raise ValueError("Cannot build a Huffman tree from no readings")
    heap = []
    for order, symbol in enumerate(sorted(counts)):
        heap.append((counts[symbol], order, ("leaf", symbol)))
    heapq.heapify(heap)
    order = len(heap)
    while len(heap) > 1:
        count_a, _, node_a = heapq.heappop(heap)   # smallest
        count_b, _, node_b = heapq.heappop(heap)   # second smallest
        heapq.heappush(heap, (count_a + count_b, order, ("node", node_a, node_b)))
        order += 1
    return heap[0][2]


def build_codes(tree):
    """Walk the tree: left adds '0', right adds '1'. Uses a stack, no recursion."""
    codes = {}
    stack = [(tree, "")]
    while stack:
        node, path = stack.pop()
        if node[0] == "leaf":
            codes[node[1]] = path or "0"           # only one symbol: use '0'
        else:
            stack.append((node[1], path + "0"))
            stack.append((node[2], path + "1"))
    return codes


def encode(readings, codes):
    """Replace every reading with its code. Returns a string of 0s and 1s."""
    return "".join([codes[value] for value in readings])


def decode(bits, codes, how_many):
    """Read bits until a full code is matched. Stops after `how_many` readings."""
    lookup = {code: symbol for symbol, code in codes.items()}
    readings, current = [], ""
    for bit in bits:
        if len(readings) == how_many:
            break                                  # the rest is padding
        current += bit
        if current in lookup:
            readings.append(lookup[current])
            current = ""
    if len(readings) != how_many:
        raise ValueError("Message is incomplete")
    return readings


def to_bytes(bits):
    """Pack the bits into real bytes, padding the end with 0s."""
    padded = bits + "0" * (-len(bits) % 8)
    return bytes(int(padded[i:i + 8], 2) for i in range(0, len(padded), 8))


def to_bits(data):
    """Unpack bytes back into a string of 0s and 1s."""
    return "".join(f"{byte:08b}" for byte in data)
