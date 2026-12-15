CHESS GAME APPLICATION
Online Chess Platform for Play, Practice and Tournaments
PROJECT REQUIREMENTS & DESIGN DOCUMENT
A full-stack, online chess platform with live tournament games where users play in real time, find opponents, practice against the computer, and track their performance.
Implementation approach
Python  •  Django  •  Django REST Framework  •  Django Channels  •  SQLite
Prepared by: Akash Soni

   Chess Game Application
   PROJECT DESCRIPTION
The Chess Game Application is a full-stack, online chess platform with live tournament games, designed to provide users with a centralized environment for playing chess, finding opponents, improving their skills, and tracking their performance.
The application acts as a centralized platform where users can manage their profiles, play matches, interact with other players, review previous games, and improve their chess skills.
The problems this project addresses are described in the Business Problem Statement; the goals and the solution are described in Objectives and Proposed Solution.
   TARGET USERS
The platform is built for four kinds of players:
    • Beginners: New to chess and still learning the rules (typically rated below 1000). They need opponents of the same level, puzzles and low-difficulty practice against the computer.
    • Intermediate/Advanced players: Play regularly and want rated games and tournaments against opponents of similar strength (rating 1000 and above). They need accurate ratings, fast matchmaking, game analysis and tournament play.
    • Friends: Groups who know each other and want to play together privately, whatever their ratings. They need a way to find each other and start a game with a room code.
    • Club members: Members of chess clubs and groups who organise or join tournaments together. They need tournament formats, live standings and a leaderboard.
   What "suitable skill level" means
Skill is measured with an Elo rating. Every new account starts with a provisional rating of 1200. A suitable opponent is a player whose rating is within 200 points of the searching player’s rating. If no opponent is found within 30 seconds, the range widens by 100 points every 30 seconds, up to 400 points, after which the player is offered a game against the AI opponent. Private rooms between friends ignore this rating range.
   BUSINESS PROBLEM STATEMENT
Chess players face the following specific problems when they try to play regularly and improve:
    1. Finding a suitable opponent. A player waits too long for a match, or is paired with someone of a very different skill level, so the game is one-sided or never starts.
    2. No board or way to play remotely. A player has no physical board or nobody nearby to play with, and must use separate websites or apps to play a live game with someone in another place.
    3. Cannot play privately with friends. Friends cannot find each other’s accounts, invite a specific person or start a game together without a simple code, and a player has no single profile that shows their rating, history and friends.
    4. Cannot review past games. Finished games are not saved, so a player cannot look up past results, replay the moves, or find the mistakes that cost them a game.
    5. No structured practice. A player who wants to improve has no daily puzzle or practice routine, and no computer opponent to play when no other player is available.
    6. No organised tournaments. Players who want competitive play have no live tournament in which they play several timed games in a set period or in rounds, against paired opponents, and are ranked at the end.
    7. Players leave games halfway. When a player loses connection or quits in the middle of a game, the opponent is left waiting with no result and no rule to end the game fairly.
    8. Unfair or unclear ratings. Players cannot tell how strong they are or how they rank. If ratings do not change correctly after wins, losses or abandoned games, matches and the leaderboard become unfair.
    9. Abusive chat and misconduct. In games with chat, a player can be harassed or abused, and there is no way to report the person or for anyone to act on the report.
   Scope
The work is split into three levels, so the most important features are built first.
Level	Features
Core (must build)	Registration, login and player profile; real-time online games with random matching by rating range; private rooms with room codes; chess rule validation (legal moves, check, checkmate, stalemate, castling, en passant) and time-control categories (Bullet, Blitz, Rapid and Classical); resign, draw offer and reconnection handling; game history, replay and PGN export; Elo ratings and leaderboard; player reports and account suspension by an administrator.
Standard	Games against the AI opponent at selected difficulty levels; friend requests and game invitations; in-game chat with a report option; notifications; tournament games (Arena, Swiss, Knockout and Round Robin) with a live lobby, registration, pairings and standings; daily chess puzzles.
Stretch (only if time allows)	Game analysis with move recommendations; tutorials and openings library; export of match history to PGN/CSV and configurable time-control presets; spectator mode for live games and tournaments; fully responsive mobile web interface.

   Out of Scope (Non-Goals)
To keep the project focused, the Chess Game Application will not:
    • Support real-money wagering or betting
    • Include live audio/video calling
    • Act as a general-purpose social network outside chess
    • Work without an internet connection (online games need a live connection)
   OBJECTIVES AND PROPOSED SOLUTION
The proposed application solves these problems by providing a centralized platform for online chess gameplay, player discovery, practice, match records, performance tracking, and tournaments.
   Problem-to-Module Mapping
Problem	Module	Expected result
1. Finding a suitable opponent	Online Play & Matchmaking; Ratings & Leaderboards	A player is paired with an opponent within the rating range (200 points, widening to 400), or is offered an AI game if none is found.
2. No board or way to play remotely	Game Management; Online Play & Matchmaking	Two players in different places play a live game in the browser without a physical board.
3. Cannot play privately with friends	Authentication & User Management; Player Discovery; Online Play & Matchmaking (private rooms and room codes)	Friends find each other through player search and start a game by sharing a room code; each player has a profile with rating, history and friends.
4. Cannot review past games	Game Records; Game Analysis	Every finished game is saved; the player can replay it move by move, export it as PGN and see move recommendations.
5. No structured practice	Learning & Puzzles; AI Gameplay	The player solves a new daily puzzle and can start a game against the computer at a chosen difficulty.
6. No organised tournaments	Tournament Management	An administrator creates a live tournament (Arena, Swiss, Knockout or Round Robin) with a time control; players register, play timed games against paired opponents, and the final standings are correct.
7. Players leave games halfway	Game Management; Online Play & Matchmaking (reconnection)	A player who disconnects can rejoin within 60 seconds with the board unchanged; otherwise the game ends and the opponent wins.
8. Unfair or unclear ratings	Ratings & Leaderboards	Ratings update after every rated game using the Elo formula and the leaderboard shows the correct order.
9. Abusive chat and misconduct	Chat & Social Interaction; Administration	A player can report a user or message; an administrator reviews the report and can suspend the account.

   Measurable Goals
The project is successful when each of the following goals can be demonstrated:
Goal	How it is demonstrated
G1. Real-time rated game	Two registered players on two different browsers finish a rated game in real time; both see every move as it is played, and the result is saved.
G2. Correct ratings	After G1, both ratings update with the standard Elo formula (K = 32). For example, if two players rated 1200 play and one wins, the winner goes to 1216 and the loser to 1184.
G3. Rating-based matching	A player rated 1200 is paired with a player between 1000 and 1400 and not with a player rated 1800; if no one is found, the AI opponent is offered.
G4. Private room	A player creates a private room, shares the room code, a friend joins with it, and the game starts.
G5. Reconnection	A player who closes the browser and returns within 60 seconds sees the same board and clock; after 60 seconds the game ends and the opponent is awarded the win.
G6. Tournament	A Swiss tournament with four registered players runs all its rounds with timed games and ends with correct standings (win = 1 point, draw = 0.5, loss = 0).
G7. Game records	A finished game appears in the match history, can be replayed move by move, and its PGN file opens correctly in another chess tool.
G8. Moderation	A reported chat message appears in the administrator’s report list; the administrator suspends the account and that user can no longer log in.
G9. Practice	A player completes a game against the AI at a chosen difficulty and solves the daily puzzle, and the answer is checked.
G10. Time controls	A Blitz game (3 minutes plus 2 seconds per move) runs with correct clocks, and a player whose clock reaches zero loses on time.

   USER ROLES
   1. Registered Player
A registered user who can play chess, connect with other players, and track personal progress.
Permissions
    • Manage personal profile
    • Find and invite players
    • Create or join game rooms
    • Play online matches against other registered players
    • Play against the AI opponent
    • View match history and statistics
    • Participate in puzzles and tournaments
    • Chat with opponents
    • View ratings and leaderboards
   2. Guest Player
A visitor who wants to try the application without creating an account.
A guest can:
    • Play local two-player games on the same device (not rated, not saved)
    • Play AI matches at the Beginner and Intermediate levels (not rated, not saved)
    • View public learning content (daily puzzle, tutorials and openings library)
A guest cannot:
    • Play online matches, or create or join private rooms
    • Get a rating, match history or PGN records
    • Chat, add friends or send game invitations
    • Register for tournaments or appear on the leaderboard
Guest activity is not stored. A guest who registers starts a new account with a provisional rating of 1200.
   3. Administrator
A platform operator responsible for maintaining a safe and reliable application.
Permissions
    • Manage registered users
    • Review user reports
    • Moderate reported content and chat
    • Manage tournaments and platform announcements
    • Review platform activity and operational reports
    • Suspend or restore accounts when required
   APPLICATION MODULES
Module	Description
Authentication & User Management	Registration, login, profiles, and account settings
Player Discovery	Search players, view profiles, and manage friends
Game Management	Create, join, resume, and manage chess matches
Online Play & Matchmaking	Real-time games, invitations, private rooms, and random matching
AI Gameplay	Play against a computer opponent at selected difficulty levels
Game Records	Match history, replay, PGN export, and saved games
Ratings & Leaderboards	Player ratings, rankings, and performance statistics
Learning & Puzzles	Daily puzzles, tutorials, openings, and practice
Game Analysis	Review completed matches and receive move recommendations
Tournament Management	Live tournament games (Arena, Swiss, Knockout, Round Robin), registration, pairings, and standings
Chat & Social Interaction	In-game chat, quick reactions, and player connections
Notification Engine	Game invitations, match updates, and reminders
Administration	User moderation, reports, and platform management

   APPLICATION FLOW
   Application Login Flow
    1. User launches the application.
    2. System provides:
        ◦ Login
        ◦ Sign Up
        ◦ Continue as Guest (limited features, see Guest Player role)
    3. On successful authentication:
        ◦ Access token/session is generated.
        ◦ User is redirected to the dashboard.
    4. The dashboard displays available game and player options.
   Dashboard Flow
After login, users can view:
    • Start a new game
    • Play against the computer
    • Find an online opponent
    • Create or join a private room
    • Friends and online players
    • Recent matches
    • Player rating and statistics
    • Daily chess puzzles
    • Active tournaments
    • Notifications
   Online Match Flow
    1. Player selects online play.
    2. Player chooses random matchmaking or a private room.
    3. For a private room:
        ◦ System creates a room.
        ◦ A room code or invitation link is generated.
        ◦ Another player joins the room.
    4. System verifies that both players are ready.
    5. A match session is created.
    6. Both players receive the same game-state updates in real time.
    7. The match ends when a terminal game result is reached or a player resigns.
    8. The result is saved in match history and relevant statistics are updated.
   AI Match Flow
    1. User selects Play Against Computer.
    2. User chooses an AI difficulty level and time control.
    3. System creates a game session.
    4. User and AI take turns.
    5. The chess engine calculates the computer's response.
    6. The game result is displayed and saved when the match ends.
   Game History Flow
    1. User opens Match History.
    2. System retrieves the user's completed matches.
    3. User selects a match.
    4. System displays:
        ◦ Players and match result
        ◦ Date and duration
        ◦ Move list
        ◦ Game notation
    5. User can replay the match or export the game record in PGN format.
   Tournament Flow
    1. An administrator creates a tournament.
    2. Tournament details (format, time control, start time) and participation rules are configured.
    3. Players register for the tournament.
    4. The system creates pairings according to the selected tournament format.
    5. Players complete their matches.
    6. Results and standings are updated.
    7. Final rankings are displayed when the tournament ends.
   MAIN FEATURES
   1. Online Chess & Tournament Games
Users can play chess with other registered players over the internet.
    • Real-time online games
    • Player invitation and acceptance
    • Private game rooms
    • Room-code joining
    • Random opponent matchmaking
    • Rated games in Bullet, Blitz, Rapid and Classical time controls
    • Live tournament games with a lobby and countdown
   2. Play Against Computer
Users can practice against a computer-controlled opponent.
    • AI opponent
    • Multiple difficulty levels
    • Configurable game time
    • New game and rematch options
   3. Player Profiles & Friends
Users can create profiles and connect with other chess players.
    • Profile creation and editing
    • Profile picture and username
    • Player search
    • View public player profiles
    • Send, accept, and reject friend requests
    • Block or report players
   4. Game History & Replay
Users can review their previous matches.
    • Completed match history
    • Match result and duration
    • Move-by-move replay
    • Save favourite matches
    • Export games in PGN format
    • Share match results (copy a link to a read-only page showing the result and moves of a completed game)
   5. Ratings & Leaderboards
The system tracks player performance and displays rankings.
    • Player rating
    • Win, loss, and draw statistics
    • Rating changes after rated matches
    • Global leaderboard
    • Weekly and monthly rankings
    • Performance dashboard
   6. Learning & Chess Puzzles
Users can improve their chess skills through structured practice.
    • Daily chess puzzles
    • Puzzle difficulty levels
    • Puzzle-solving history
    • Interactive chess tutorials
    • Chess opening library
    • Hints for selected puzzles
   7. Game Analysis
Users can review completed matches to understand their performance.
    • Analyze completed games
    • Identify inaccurate moves and mistakes
    • Suggest stronger moves
    • Display evaluation information
    • Review analysis move by move
   8. Tournament Management
Users can participate in organized chess competitions.
    • Create tournaments
    • Register and withdraw participants
    • Configure tournament details
    • Generate match pairings
    • Track match results
    • Display tournament standings
    • Tournament formats: Arena, Swiss, Knockout and Round Robin
    • Live tournament lobby with start-time countdown
    • Automatic pairing of the next game or round
    • Time-control category for each tournament (Bullet, Blitz, Rapid or Classical)
   9. Chat & Social Interaction
Players can communicate while using the platform.
    • In-game text chat
    • Quick messages and emojis
    • Friend management
    • Player blocking and reporting
   10. Notifications
The system informs users about relevant activities.
    • Game invitations
    • Invitation acceptance or rejection
    • Match-start notifications
    • Rematch requests
    • Friend requests
    • Tournament updates
    • Result notifications
   FUNCTIONAL REQUIREMENTS
   Module 1 --- Authentication & User Management
Features
    • User registration
    • User login and logout
    • JWT-based authentication
    • Profile management
    • Password reset
    • Guest access (limited features, see Guest Player role)
APIs
Register User
POST /api/auth/register
Request
{
  "username": "chess_player",
  "email": "player@example.com",
  "password": "Password123"
}
Response
{
  "message": "User registered successfully"
}
Login
POST /api/auth/login
Request
{
  "email": "player@example.com",
  "password": "Password123"
}
Response
{
  "access_token": "jwt_access_token",
  "token_type": "bearer"
}
   Module 2 --- Player & Friend Management
Features
    • Search players by username
    • View player profiles
    • Send friend requests
    • Accept or reject friend requests
    • Remove friends
    • Block and report players
APIs
Search Players
GET /api/players?query=chess_player
Send Friend Request
POST /api/friends/requests
Request
{
  "receiver_id": "user_uuid"
}
Respond to Friend Request
PATCH /api/friends/requests/{requestId}
Request
{
  "status": "ACCEPTED"
}
   Module 3 --- Game Management
Features
    • Create a new game
    • Join an existing game
    • Create private rooms
    • Generate room codes
    • Configure time controls
    • Resign a match
    • Offer and accept a draw
    • Resume eligible active games
APIs
Create Game
POST /api/games
Request
{
  "game_mode": "PRIVATE",
  "time_control": {
    "initial_seconds": 600,
    "increment_seconds": 5
  }
}
Response
{
  "game_id": "game_uuid",
  "room_code": "ABCD1234",
  "status": "WAITING"
}
Join Game
POST /api/games/join
Request
{
  "room_code": "ABCD1234"
}
Get Game Details
GET /api/games/{gameId}
Resign Game
POST /api/games/{gameId}/resign
   Module 4 --- Online Play & Matchmaking
Features
    • Random opponent matchmaking
    • Rated games in Bullet, Blitz, Rapid and Classical time controls
    • Private room invitations
    • Real-time game updates
    • Player connection status
    • Reconnection handling
    • Rematch requests
APIs
Join Matchmaking Queue
POST /api/matchmaking/queue
Leave Matchmaking Queue
DELETE /api/matchmaking/queue
Create Game Invitation
POST /api/games/{gameId}/invitations
Real-Time Communication
Use WebSockets for:
    • Joining a game session
    • Sending a move
    • Receiving opponent moves
    • Updating clocks
    • Sending chat messages
    • Handling player disconnections and reconnections
Example event names:
    • game.join
    • game.move
    • game.state
    • game.clock
    • game.resign
    • game.chat
    • game.reconnect
   Module 5 --- AI Gameplay
Features
    • Play against computer
    • Select AI difficulty
    • Generate AI moves
    • Configure time controls
    • Restart AI matches
APIs
Create AI Game
POST /api/ai/games
Request
{
  "difficulty": "INTERMEDIATE",
  "time_control": {
    "initial_seconds": 600,
    "increment_seconds": 0
  }
}
Request AI Move
POST /api/ai/games/{gameId}/move
The backend should validate the player's move, update the game state, request an AI response from the chess engine, and return the updated position.
   Module 6 --- Game Records & Replay
Features
    • Store completed games
    • Retrieve match history
    • View move notation
    • Replay previous games
    • Export PGN records
    • Share match results (copy a link to a read-only page showing the result and moves of a completed game)
APIs
Get Match History
GET /api/users/me/games
Get Game Record
GET /api/games/{gameId}/record
Export PGN
GET /api/games/{gameId}/export/pgn
   Module 7 --- Ratings & Leaderboards
Features
    • Calculate player ratings
    • Update ratings after eligible matches
    • Track wins, losses, and draws
    • Display global rankings
    • Display weekly and monthly rankings
    • View player statistics
APIs
Get My Statistics
GET /api/users/me/statistics
Get Leaderboard
GET /api/leaderboard?period=weekly
Get Player Rating
GET /api/players/{playerId}/rating
   Module 8 --- Learning & Puzzles
Features
    • Daily chess puzzle
    • Puzzle categories and difficulty levels
    • Submit puzzle solutions
    • Track puzzle progress
    • Tutorials and opening library
    • Hints for puzzles
APIs
Get Daily Puzzle
GET /api/puzzles/daily
Submit Puzzle Solution
POST /api/puzzles/{puzzleId}/attempts
Get Learning Content
GET /api/learning/openings
   Module 9 --- Game Analysis
Features
    • Analyze completed matches
    • Evaluate positions
    • Identify mistakes and inaccuracies
    • Recommend stronger moves
    • Display move-by-move analysis
APIs
Analyze Game
POST /api/games/{gameId}/analysis
Get Analysis
GET /api/games/{gameId}/analysis
   Module 10 --- Tournament Management
Features
    • Create tournaments
    • Update tournament details
    • Register participants
    • Generate pairings
    • Submit and verify results
    • View tournament standings
    • Choose a tournament format: Arena, Swiss, Knockout or Round Robin
    • Set the time control and start time
    • Live lobby, automatic next-round pairing and live standings
APIs
Create Tournament
POST /api/tournaments
Request
{
  "name": "Weekend Chess Cup",
  "format": "ROUND_ROBIN",
  "max_players": 16
}
Register for Tournament
POST /api/tournaments/{tournamentId}/register
Get Standings
GET /api/tournaments/{tournamentId}/standings
Get Current Round Pairings
GET /api/tournaments/{tournamentId}/rounds/current
Withdraw from Tournament
DELETE /api/tournaments/{tournamentId}/register
   Module 11 --- Chat & Notifications
Features
    • In-game chat
    • Quick messages and emojis
    • Game invitation notifications
    • Friend request notifications
    • Tournament notifications
    • Match result notifications
    • Notification preferences
APIs
Send Chat Message
POST /api/games/{gameId}/messages
Get Notifications
GET /api/notifications
Mark Notification as Read
PATCH /api/notifications/{notificationId}/read
   COMPLEXITY LEVEL 1
   Chess Rules & Game State Engine
   Objective
Implement a reliable chess rules engine that manages the complete game state and ensures that all matches follow standard chess rules.
   RULES & VALIDATIONS
1. Legal Move Validation
    • Validate moves according to the movement rules of each piece.
    • Prevent moves that leave the player's own king in check.
    • Reject moves made by the wrong player.
    • Reject moves after the game has ended.
2. Special Chess Moves
    • Castling
    • En passant
    • Pawn promotion
    • Promotion choice among queen, rook, bishop, and knight
3. Game-End Detection
Detect:
    • Checkmate
    • Stalemate
    • Draw by insufficient material
    • Draw by repetition
    • Fifty-move and other applicable draw rules
    • Resignation
    • Timeout
4. Game State Management
Maintain:
    • Current board position
    • Current player turn
    • Move history
    • Castling rights
    • En passant target
    • Half-move and full-move counters
    • Game status and result
5. Match Integrity Rules
    • Only players assigned to a game can make moves.
    • A move must be validated by the backend.
    • A move must be applied only once.
    • Concurrent or stale moves must be rejected safely.
    • Game results must be stored consistently.
   Expected Design
The chess rules engine should be independent of the API and user-interface layers.
Example:
GameService
    -> IChessEngine
        -> ChessRulesEngine
A library such as python-chess may be used for move validation, game-state management, notation, and PGN support.
   NOTIFICATION ENGINE
   Notification Types
    • Game invitations
    • Friend requests
    • Match-start alerts
    • Rematch requests
    • Tournament updates
    • Match completion
    • System announcements
   Notification Channels
In-App Notifications
Display notifications inside the application and maintain read/unread status.
Email Notifications
Support email notifications for:
    • Account-related events
    • Game invitations
    • Tournament announcements
    • Important account alerts
Expected Design
INotificationService
├── InAppNotificationService
├── EmailNotificationService
└── WebSocketNotificationService
   COMPLEXITY LEVEL 2
   AI Chess Opponent & Game Analysis
   Objective
Enhance the application with chess-engine integration to provide computer opponents and meaningful analysis of completed games.
   AI FEATURES
1. AI Opponent
Allow users to play against a computer-controlled opponent.
    • Multiple difficulty settings
    • Engine-generated moves
    • Configurable thinking limits
    • Match result tracking
2. Game Analysis
Analyze completed games and provide:
    • Position evaluation
    • Best-move recommendations
    • Mistake and blunder identification
    • Move-by-move review
3. Learning Recommendations
Use game and puzzle history to suggest:
    • Areas where the player can improve
    • Relevant chess puzzles
    • Opening concepts to practice
    • Training recommendations
   AI INTEGRATION
Supported Chess Engine
    • Stockfish
Expected Design
IAIChessService
├── StockfishAdapter
└── ChessAnalysisService
Business services should depend on abstractions rather than directly depending on a specific engine implementation.
Example:
GameAnalysisService
    -> IAIChessService
   SOLUTION REQUIREMENTS
The solution must include:
    1. REST APIs using standard HTTP methods.
    2. Relational SQL database design.
    3. Proper layered architecture.
    4. SOLID principles implementation.
    5. Clean Code practices.
    6. Unit and integration testing.
    7. API documentation.
    8. Chess rules and game-state engine.
    9. Real-time communication using WebSockets.
    10. Secure authentication and authorization.
    11. Error handling and input validation.
    12. Game history and PGN support.
    13. AI chess-engine integration.
    14. Notification system.
    15. Git-based development workflow.
   TECH STACK
Layer	Technology
Frontend	React.js
Backend	Python 3.11+ (Django + Django REST Framework)
Database	SQLite (dev) / PostgreSQL (prod)
ORM	Django ORM
Authentication	JWT (djangorestframework-simplejwt)
Real-Time Communication	Django Channels (WebSockets)
Chess Rules & PGN	python-chess
AI Chess Engine	Stockfish
Version Control	Git & GitHub
Channel Layer & Cache	Redis (Django Channels layer, caching, matchmaking queue)
Deployment	Docker, Nginx, ASGI server (Daphne/Uvicorn), GitHub Actions CI/CD

   EXPECTED OUTCOME
The project is complete when the Core and Standard features in the Scope are working end to end and each of the measurable goals G1 to G10 (see Objectives and Proposed Solution) can be demonstrated.
   DATA MODEL (RELATIONAL SQL)
   Table: users
Column	Type	Meaning
id	INTEGER PK	Auto-increment user ID
username	TEXT UNIQUE	Public player handle
email	TEXT UNIQUE	Account email
password_hash	TEXT	BCrypt hashed password
role	TEXT	PLAYER / ADMIN
rating	INTEGER	Current Elo rating (default 1200)
status	TEXT	ACTIVE / SUSPENDED

   Table: games
Column	Type	Meaning
id	INTEGER PK	Auto-increment game ID
white_player_id	INTEGER FK	References users(id)
black_player_id	INTEGER FK	References users(id) (nullable for AI)
mode	TEXT	ONLINE / PRIVATE / AI / LOCAL
status	TEXT	WAITING / ACTIVE / COMPLETED / CANCELLED
winner_id	INTEGER FK	References users(id) (nullable for draw)
pgn	TEXT	Full Portable Game Notation record
created_at	DATETIME	Match creation timestamp

   Table: moves
Column	Type	Meaning
id	INTEGER PK	Auto-increment move ID
game_id	INTEGER FK	References games(id)
move_number	INTEGER	Sequential ply/turn number
player_id	INTEGER FK	Player who made the move
notation	TEXT	Standard Algebraic Notation (e.g., Nf3)
fen_after	TEXT	Board state (FEN) after move

   COMPLEXITY LEVEL 1 — Smart Rules & Move Validation Engine
   Objective
Enhance the system with:
    • Rule-based legal move validations (check, checkmate, stalemate, castling, en passant)
    • Turn-order and time-control enforcement
    • Rating calculation workflows (Elo)
   Expected Design
IMoveValidator
├── StandardMoveValidator
└── CastlingAndEnPassantValidator

IRatingCalculator
├── StandardEloCalculator
└── ProvisionalEloCalculator
Business services depend only on abstractions:
GameService -> IGameRepository, IMoveValidator, IRatingCalculator
MatchmakingService -> IGameRepository, IPlayerRepository
   COMPLEXITY LEVEL 2 — External Chess Engine & AI Integration
   Objective
Integrate an external chess engine (e.g., Stockfish) for AI opponents and post-game move analysis.
   Important Scope Boundary
In scope	Out of scope
Request best move at configured difficulty	Train custom neural-network chess models
Evaluate board FEN for post-game hints	Real-time video/voice streaming
Map engine output to legal Move objects	External gambling or real-money wagering

   Expected Design
IChessEngineClient
├── StockfishEngineClient
└── MockChessEngineClient
   DESIGN EXPECTATION
   Layered Architecture
UI / Django Views & DRF ViewSets
 -> Services (GameService, MatchmakingService, RatingService, AnalysisService)
   -> Django ORM Repositories / Validators / Engine Clients
     -> Relational SQL Database (SQLite / PostgreSQL)
   SOLUTION REQUIREMENTS
The solution must include:
    1. Clear modular Django architecture (Views/ViewSets → Services → Repositories/Models)
    2. Relational SQL database with foreign keys
    3. SOLID principles implementation
    4. Clean code practices (meaningful names, small functions, constants)
    5. Rule-based move validation and Elo rating calculation
    6. Real-time game state synchronization
    7. Unit and integration testing
    8. Git-based development workflow

   USE CASES
#	Module	Use Case	Who	Outcome
1	Authentication & User Management	Register an account	Visitor	Account created with a provisional rating of 1200. Duplicate or invalid details are rejected.
2		Log in and log out	Registered player, Administrator	Session starts on valid credentials. Suspended accounts are refused.
3		Use the app as a guest	Guest	Guests can try local play, limited AI and the daily puzzle. Online, rated, chat and friend features are blocked with a prompt to register.
4		Manage profile	Registered player	Profile with rating and history is viewed and edited. This is the single CRUD use case.
5	Player Discovery	Search players (Standard)	Registered player	A player is found by username and their profile opens.
6		Send a friend request (Standard)	Registered player	A request is sent. Requests to yourself or to an existing friend are rejected.
7		Respond to a friend request (Standard)	Registered player	Accepting adds both players to each other's friend list. Declining discards the request.
8		Remove a friend (Standard)	Registered player	Both players are removed from each other's friend list, and game invitations between them are no longer allowed.
9	Online Play & Matchmaking	Find a random opponent	Registered player	Player is paired within 200 rating points and a rated game starts for both.
10		Widen the matching range	System	If no match is found in 30 seconds, the range widens by 100 points every 30 seconds, up to 400.
11		Fall back to an AI game	System, Registered player	If no one is found within 400 points, the player is offered a game against the AI.
12		Create a private room	Registered player	A unique room code is generated.
13		Join a private room by code	Registered player	A valid code for a room that is not full starts the game, regardless of rating.
14		Invite a friend to a game (Standard)	Registered player	Friend is invited and the game starts once they accept.
15		Reconnect to a game	Registered player	Returning within 60 seconds restores the same board and clock.
16		Forfeit on disconnect timeout	System	After 60 seconds without return, the game ends and the opponent is awarded the win.
17	Game Management
	Start a timed game	Registered player	Game starts in Bullet, Blitz, Rapid or Classical with the clock and increment set.
18		Make a legal move	Registered player	Server validates the move, illegal moves are rejected, and both players see it instantly.
19		Castling and en passant	Registered player	These special moves are allowed only when their rule conditions are met.
20		Handle check	System	King in check must be resolved. Moves that leave it in check are rejected.
21		Detect checkmate	System	Game ends and the winner is declared.
22		Detect stalemate	System	Game ends in a draw.
23		Resign	Registered player	Game ends and the opponent wins.
24		Offer and respond to a draw	Registered player	Accepting ends the game as a draw. Declining continues the game.
25		Lose on time	System	A player whose clock reaches zero loses.
26		Play a local two-player game	Guest	Two people play on one device. The game is not rated or saved.
27	AI Gameplay	Play against the AI (Standard)	Registered player, Guest	Game is played at the chosen difficulty. Guests get Beginner and Intermediate only, and nothing is saved for them.
28	Game Records
	Save a finished game	System	Moves, result and time control are stored when a game ends.
29		Replay a past game	Registered player	Player picks a game from history and steps through it move by move.
30		Export a game as PGN	Registered player	A PGN file downloads and opens correctly in another chess tool.
31	Ratings & Leaderboards
	Update ratings after a rated game	System	Elo formula (K = 32) applies, so 1200 vs 1200 gives 1216 and 1184.
32		Rate an abandoned game	System	A forfeited game changes both ratings correctly.
33		Rank the leaderboard	System, Registered player	Rated players are ordered by rating. Guests do not appear.
34	Learning & Puzzles	Solve the daily puzzle (Standard)	Registered player	Submitted answer is checked and the player gets feedback.
35	Chat & Social Interaction
	Chat during a game (Standard)	Registered player	Message reaches the opponent. Only the two players in that game can chat.
36		Report a user or message (Standard)	Registered player	Report with a reason appears in the administrator's list.
37	Notification Engine	Respond to a game invitation notification (Standard)	Registered player	Accepting starts the game. Declining notifies the sender.
38	Administration	Review a report	Administrator	The reported message is read and the report is dismissed or acted on.
39		Suspend an account	Administrator	User can no longer log in.
40		Restore an account	Administrator	Suspended user can log in again.
