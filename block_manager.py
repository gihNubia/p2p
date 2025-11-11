import os

class BlockManager:
    def __init__(self, filename, block_size, has_file=False):
        self.filename = filename
        self.block_size = block_size
        self.blocks = {}
        self.file_size = os.path.getsize(filename) if has_file else None
        if has_file:
            self._split_file()

    def _split_file(self):
        with open(self.filename, 'rb') as f:
            data = f.read()
        self.blocks = {i: data[i:i+self.block_size] for i in range(0, len(data), self.block_size)}

    def get_block(self, index):
        return self.blocks.get(index)

    def save_block(self, index, data):
        self.blocks[index] = data

    def get_missing_indices(self):
        max_idx = max(self.blocks.keys()) if self.blocks else 0
        return [i for i in range(max_idx+1) if i not in self.blocks]

    def is_complete(self):
        if not self.file_size:
            return False
        expected_blocks = (self.file_size + self.block_size - 1) // self.block_size
        return len(self.blocks) == expected_blocks

    def reassemble_file(self):
        sorted_blocks = [self.blocks[i] for i in sorted(self.blocks.keys())]
        with open("downloaded_" + self.filename, 'wb') as f:
            for b in sorted_blocks:
                f.write(b)
