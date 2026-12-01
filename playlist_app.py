"""
PLAYLIST MANAGER (Streamlit UI)  -  DSA Mini Project
----------------------------------------------------
Data structures used:
  1. Singly Linked List  -> stores the songs
  2. Stack (LIFO)        -> play history ("Previous")
  3. Queue (FIFO)        -> "Up Next" list
  4. Bubble Sort         -> sort playlist by title

NEW: real audio playback. Each song can have an audio file (mp3/wav/ogg/m4a)
or an audio URL attached to it, and the player plays it when the song is
"Now Playing".

Run with:   streamlit run playlist_app.py
(needs a recent Streamlit for autoplay:  pip install -U streamlit)
"""

import streamlit as st


# =====================================================================
#                      DSA PART  (no UI code here)
# =====================================================================

# ---------- Linked List Node ----------
class Song:
    def __init__(self, title, artist, audio=None, mime=None):
        self.title = title
        self.artist = artist
        self.audio = audio      # bytes (uploaded file) OR str (URL) OR None
        self.mime = mime        # e.g. "audio/mpeg"
        self.next = None


# ---------- Stack (play history) ----------
class Stack:
    def __init__(self, capacity=100):
        self.data = []
        self.capacity = capacity

    def is_empty(self):
        return len(self.data) == 0

    def is_full(self):
        return len(self.data) == self.capacity

    def push(self, item):
        if not self.is_full():
            self.data.append(item)

    def pop(self):
        return self.data.pop()

    def items_top_first(self):
        return list(reversed(self.data))


# ---------- Queue (Up Next) ----------
class Queue:
    def __init__(self, capacity=50):
        self.data = []
        self.capacity = capacity

    def is_empty(self):
        return len(self.data) == 0

    def is_full(self):
        return len(self.data) == self.capacity

    def enqueue(self, item):
        if not self.is_full():
            self.data.append(item)

    def dequeue(self):
        return self.data.pop(0)

    def items_front_first(self):
        return list(self.data)


# ---------- Playlist (Linked List + Stack + Queue) ----------
# Every operation RETURNS a message so that the UI can show it on screen.
class Playlist:
    def __init__(self):
        self.head = None
        self.current = None          # song that is playing now
        self.history = Stack()
        self.up_next = Queue()

    def length(self):
        n = 0
        temp = self.head
        while temp is not None:
            n += 1
            temp = temp.next
        return n

    def find_song(self, title):
        temp = self.head
        while temp is not None:
            if temp.title.lower() == title.lower():
                return temp
            temp = temp.next
        return None

    # traverse the linked list and give back every song (used by the UI)
    def traverse(self):
        songs = []
        temp = self.head
        while temp is not None:
            songs.append(temp)
            temp = temp.next
        return songs

    # 1. Insert at end
    def add_song(self, title, artist, audio=None, mime=None):
        new_song = Song(title, artist, audio, mime)
        if self.head is None:
            self.head = new_song
        else:
            temp = self.head
            while temp.next is not None:
                temp = temp.next
            temp.next = new_song
        return f"Song added: {title}"

    # 2. Insert at a position (1-based)
    def insert_at(self, pos, title, artist, audio=None, mime=None):
        length = self.length()
        if pos < 1 or pos > length + 1:
            return f"Invalid position! Choose between 1 and {length + 1}."
        new_song = Song(title, artist, audio, mime)
        if pos == 1:
            new_song.next = self.head
            self.head = new_song
        else:
            temp = self.head
            for _ in range(pos - 2):
                temp = temp.next
            new_song.next = temp.next
            temp.next = new_song
        return f"Song inserted at position {pos}."

    # 3. Delete by title
    def delete_song(self, title):
        if self.head is None:
            return "Playlist is empty!"
        temp = self.head
        prev = None
        while temp is not None and temp.title.lower() != title.lower():
            prev = temp
            temp = temp.next
        if temp is None:
            return "Song not found!"
        if prev is None:
            self.head = temp.next
        else:
            prev.next = temp.next
        if self.current is temp:
            self.current = None
        return f"Deleted: {temp.title}"

    # 4. Search by title
    def search_song(self, title):
        temp = self.head
        pos = 1
        while temp is not None:
            if temp.title.lower() == title.lower():
                return f"Found at position {pos}: {temp.title} - {temp.artist}"
            temp = temp.next
            pos += 1
        return "Song not found!"

    # helper: play a song and push the old one onto the history stack
    def play_song(self, song):
        if self.current is not None:
            self.history.push(self.current.title)
        self.current = song
        return f"Now Playing: {song.title} - {song.artist}"

    # 5. Add to Up Next queue
    def add_to_queue(self, title):
        if self.find_song(title) is None:
            return "Song not found in playlist!"
        if self.up_next.is_full():
            return "Queue is full!"
        self.up_next.enqueue(title)
        return f"Added to Up Next: {title}"

    # 6. Play next (queue first, else next in the list)
    def play_next(self):
        if self.head is None:
            return "Playlist is empty!"
        while not self.up_next.is_empty():
            song = self.find_song(self.up_next.dequeue())
            if song is not None:
                return self.play_song(song)
        if self.current is None:
            return self.play_song(self.head)
        if self.current.next is not None:
            return self.play_song(self.current.next)
        return "End of playlist reached."

    # 7. Play previous (pop from the stack)
    def play_previous(self):
        if self.history.is_empty():
            return "No previous song in history!"
        song = self.find_song(self.history.pop())
        if song is None:
            return "Previous song no longer exists in the playlist."
        self.current = song
        return f"Now Playing (previous): {song.title} - {song.artist}"

    # 8. Bubble sort by title
    def sort_by_title(self):
        if self.head is None or self.head.next is None:
            return "Nothing to sort."
        swapped = True
        while swapped:
            swapped = False
            temp = self.head
            while temp.next is not None:
                if temp.title.lower() > temp.next.title.lower():
                    # swap ALL the data (audio too), so the song keeps its sound
                    temp.title, temp.next.title = temp.next.title, temp.title
                    temp.artist, temp.next.artist = temp.next.artist, temp.artist
                    temp.audio, temp.next.audio = temp.next.audio, temp.audio
                    temp.mime, temp.next.mime = temp.next.mime, temp.mime
                    if self.current is temp:
                        self.current = temp.next
                    elif self.current is temp.next:
                        self.current = temp
                    swapped = True
                temp = temp.next
        return "Playlist sorted by title (A to Z)."


# =====================================================================
#                           UI PART (Streamlit)
# =====================================================================

st.set_page_config(page_title="Playlist Manager", page_icon="🎵", layout="wide")

# Streamlit re-runs this file on every click, so we keep the playlist
# in session_state so that it is not lost.
if "pl" not in st.session_state:
    pl = Playlist()
    pl.add_song("Shape of You", "Ed Sheeran")
    pl.add_song("Blinding Lights", "The Weeknd")
    pl.add_song("Faded", "Alan Walker")
    st.session_state.pl = pl
    st.session_state.msg = (
        "Welcome! Three sample songs are loaded (without audio). "
        "Add your own songs with an audio file or URL to hear them."
    )
    st.session_state.uploader_id = 0     # used to reset the file uploader
    st.session_state.autoplay = False    # play only right after a play action

pl = st.session_state.pl


def set_msg(text):
    st.session_state.msg = text


# ---------- button actions (callbacks) ----------
def action_add():
    title = st.session_state.in_title.strip()
    artist = st.session_state.in_artist.strip() or "Unknown"
    pos = int(st.session_state.in_pos)
    url = st.session_state.in_url.strip()
    uploaded = st.session_state.get(f"in_audio_{st.session_state.uploader_id}")

    if not title:
        set_msg("Please type a song title.")
        return

    # decide where the sound comes from: uploaded file wins over URL
    audio, mime = None, None
    if uploaded is not None:
        audio = uploaded.getvalue()
        mime = uploaded.type or "audio/mpeg"
    elif url:
        audio = url
        mime = "audio/mpeg"

    if pos == 0:
        set_msg(pl.add_song(title, artist, audio, mime))
    else:
        set_msg(pl.insert_at(pos, title, artist, audio, mime))

    st.session_state.in_title = ""
    st.session_state.in_artist = ""
    st.session_state.in_url = ""
    st.session_state.in_pos = 0
    st.session_state.uploader_id += 1    # new key = empty file uploader


def action_delete():
    title = st.session_state.in_find.strip()
    set_msg(pl.delete_song(title) if title else "Please type a song title.")


def action_search():
    title = st.session_state.in_find.strip()
    set_msg(pl.search_song(title) if title else "Please type a song title.")


def action_queue():
    title = st.session_state.in_queue
    set_msg(pl.add_to_queue(title) if title else "Playlist is empty!")


def action_play(fn):
    """Run a playback action (previous / next) and start the audio."""
    set_msg(fn())
    st.session_state.autoplay = True


def action_play_this(title):
    """Play button next to a song in the list."""
    song = pl.find_song(title)
    if song is not None:
        set_msg(pl.play_song(song))
        st.session_state.autoplay = True


# ---------- sidebar : inputs ----------
with st.sidebar:
    st.header("🎛️ Controls")

    st.subheader("➕ Add a song")
    st.text_input("Song title", key="in_title")
    st.text_input("Artist", key="in_artist")
    st.file_uploader("Audio file (optional)",
                     type=["mp3", "wav", "ogg", "m4a"],
                     key=f"in_audio_{st.session_state.uploader_id}")
    st.text_input("...or audio URL (optional)", key="in_url",
                  placeholder="https://example.com/song.mp3")
    st.number_input("Position (0 = add at end)", min_value=0, step=1,
                    key="in_pos", value=0)
    st.button("Add song", on_click=action_add, use_container_width=True)

    st.subheader("🔍 Search / Delete")
    st.text_input("Song title", key="in_find")
    c1, c2 = st.columns(2)
    c1.button("Search", on_click=action_search, use_container_width=True)
    c2.button("Delete", on_click=action_delete, use_container_width=True)

    st.subheader("⏭️ Up Next queue")
    titles = [s.title for s in pl.traverse()]
    st.selectbox("Choose a song", titles, key="in_queue")
    st.button("Add to Up Next", on_click=action_queue, use_container_width=True)

# ---------- main page ----------
st.title("🎵 Playlist Manager")
st.caption("DSA Mini Project: Linked List + Stack + Queue + Sorting")

st.info(st.session_state.msg)

# playback controls
b1, b2, b3 = st.columns(3)
b1.button("⏮️ Previous", on_click=action_play, args=(pl.play_previous,),
          use_container_width=True)
b2.button("⏭️ Next", on_click=action_play, args=(pl.play_next,),
          use_container_width=True)
b3.button("🔤 Sort A to Z", on_click=lambda: set_msg(pl.sort_by_title()),
          use_container_width=True)

# now playing banner + REAL AUDIO PLAYER
if pl.current is not None:
    st.success(f"🔊 Now Playing:  **{pl.current.title}**  by  {pl.current.artist}")
    if pl.current.audio is not None:
        # autoplay only right after Previous / Next / ▶ was pressed,
        # otherwise every other click would restart the song
        should_autoplay = st.session_state.autoplay
        st.session_state.autoplay = False
        src = pl.current.audio
        is_youtube = isinstance(src, str) and ("youtube.com" in src or "youtu.be" in src)
        if is_youtube:
            # YouTube pages are not audio files, so use the video embed
            st.video(src, autoplay=should_autoplay)
        else:
            st.audio(src,
                     format=pl.current.mime or "audio/mpeg",
                     autoplay=should_autoplay)
    else:
        st.caption("🔇 This song has no audio attached. "
                   "Add it again with an audio file or URL to hear it.")
else:
    st.warning("Nothing is playing. Press Next to start.")

# the three data structures, side by side
col_list, col_queue, col_stack = st.columns([2, 1, 1])

with col_list:
    st.subheader("📋 Playlist (Linked List)")
    songs = pl.traverse()
    if not songs:
        st.write("Playlist is empty.")
    else:
        for i, s in enumerate(songs, start=1):
            c_play, c_text = st.columns([1, 8])
            c_play.button("▶", key=f"play_{i}_{s.title}",
                          on_click=action_play_this, args=(s.title,))
            playing = "  🔊" if s is pl.current else ""
            has_audio = "🎧" if s.audio is not None else "🔇"
            c_text.markdown(f"**{i}. {s.title}** - {s.artist}  {has_audio}{playing}")
        chain = " → ".join(f"[{s.title}]" for s in songs) + " → None"
        st.caption("How it looks inside (head → ... → None):")
        st.code(chain, language=None)

with col_queue:
    st.subheader("🎟️ Up Next (Queue)")
    q = pl.up_next.items_front_first()
    if not q:
        st.write("Queue is empty.")
    else:
        for i, t in enumerate(q, start=1):
            label = "  ← front" if i == 1 else ""
            st.markdown(f"{i}. {t}{label}")
    st.caption("FIFO: first in, first out")

with col_stack:
    st.subheader("🍽️ History (Stack)")
    h = pl.history.items_top_first()
    if not h:
        st.write("History is empty.")
    else:
        for i, t in enumerate(h, start=1):
            label = "  ← top" if i == 1 else ""
            st.markdown(f"{t}{label}")
    st.caption("LIFO: last in, first out")

# DSA explanation for the teacher
with st.expander("📚 Where is DSA used in this project?"):
    st.markdown(
        """
| Feature | Data structure | Why |
|---|---|---|
| Store songs, add / insert / delete / search | **Linked list** | No shifting of elements, size can grow |
| Previous button | **Stack (LIFO)** | Last song played comes back first |
| Up Next list | **Queue (FIFO)** | First song added plays first |
| Sort A to Z | **Bubble sort** | Simple sorting technique, O(n²) |
        """
    )