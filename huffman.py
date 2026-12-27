import heapq # use it to get the two smallest counts quickly

# Count how many times each reading appears
# Time - O(n)
def count_symbols(readings):
    counts = {}
    
    for value in readings:
        # if present in counts
        if value in counts:
            counts[value] = counts[value] + 1 
        # if not present in counts
        else:
            counts[value] = 1
            
    return counts

# Join the two smallest counts to build the Huffman tree
# Keep merging until became one tree
# Time - O(k log k)
def build_tree(counts):
    if not counts:
        # cant use print here or else will crash (trust me)
        raise ValueError("Cannot build a Huffman tree from no readings")
    
    # store reading
    heap = []
    
    for order, reading in enumerate(sorted(counts)):
        heap.append((counts[reading], order, ("leaf", reading)))
    
    # arrange it so the smallest is in front
    heapq.heapify(heap)
    order = len(heap)
    
    while len(heap) > 1:
        count_a, _, node_a = heapq.heappop(heap)   # smallest
        count_b, _, node_b = heapq.heappop(heap)   # second smallest
        heapq.heappush(heap, (count_a + count_b, order, ("node", node_a, node_b)))
        order += 1
        
    bag = heap[0]
    return bag[2]

# add 0 on left, 1 on right for the binary code
def build_codes(tree):
    codes = {}
    stack = [(tree, "")]
    
    while len(stack) > 0:
        node, path = stack.pop()
        
        # if below no child
        if node[0] == "leaf":
            # use code but if only one ready then use 0
            codes[node[1]] = path or "0"
        # if below have child
        else:
            stack.append((node[1], path + "0"))
            stack.append((node[2], path + "1"))
            
    return codes

# stick the binary code together
def encode(readings, codes):
    return "".join([codes[value] for value in readings])

# split the encode
def decode(bits, codes, total_readings):
    lookup = {}
    
    for reading, code in codes.items():
        lookup[code] = reading
    
    readings, current = [], ""
    
    for bit in bits:
        # stop when have all the readings
        if len(readings) == total_readings:
            break        
                                  
        current += bit
        
        if current in lookup:
            readings.append(lookup[current])
            current = ""
            
    if len(readings) != total_readings:
        raise ValueError("Message is incomplete")
    
    return readings

# pack the bits into bytes (into numbers 0-255)
def to_bytes(bits):
    # add zero at the end if not enough 8 bits
    padded = bits + "0" * (-len(bits) % 8)
    
    return bytes(int(padded[i:i + 8], 2) for i in range(0, len(padded), 8))

# unpack the bytes into bits (0, 1)
def to_bits(data):
    return "".join(f"{byte:08b}" for byte in data)