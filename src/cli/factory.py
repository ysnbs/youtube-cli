from ..youtube.client import YouTubeClient
from ..youtube.interaction import YouTubeInteractions
from ..youtube.search import YouTubeSearch
from ..youtube.history import History
from ..youtube.playlist import Playlist
from ..youtube.profile import Profile
class Services:

    def __init__(self):
        client = YouTubeClient()

        self.interactions = YouTubeInteractions(client)
        self.search = YouTubeSearch(client)
        self.history = History(client)
        self.profile = Profile(client)
        self.playlist = Playlist(client)
