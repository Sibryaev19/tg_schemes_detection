import os

class DBImitation:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self._posts_file_name = os.path.join(current_dir, 'result.txt')
        self._channels_file_name = os.path.join(current_dir, 'channels.txt')

    async def get_channels(self):
        channels_list = []
        with open(self._channels_file_name, 'r') as file:
            for channel in file.readlines():
                channels_list.append(channel[:-1])
        return channels_list

    async def add_channels(self, new_channels_list):
        with open(self._channels_file_name, 'a', encoding='utf-8') as file:
            for channel in new_channels_list:
                file.write(f"{channel}\n")

    async def write_post(self, post_data):
        with open(self._posts_file_name, 'a', encoding='utf-8') as file:
            for key in post_data.keys():
                file.write(f"{key} = {post_data[key]}\n")
            file.write('\n')

    async def write_posts(self, post_arr):
        for post in post_arr:
            await self.write_post(post)


DB = DBImitation()
