import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { ROUTES } from './app/routes'
import AppLayout from './components/AppLayout'
import ProtectedRoute from './components/ProtectedRoute'
import { AuthProvider, useAuth } from './context/AuthContext'
import AuthPage from './pages/AuthPage'
import DailyPuzzlePage from './pages/DailyPuzzlePage'
import DashboardPage from './pages/DashboardPage'
import GameReplayPage from './pages/GameReplayPage'
import GameRoomPage from './pages/GameRoomPage'
import LeaderboardPage from './pages/LeaderboardPage'
import LocalGamePage from './pages/LocalGamePage'
import MatchHistoryPage from './pages/MatchHistoryPage'
import ModerationPage from './pages/ModerationPage'
import PlayAIPage from './pages/PlayAIPage'
import PlayLobbyPage from './pages/PlayLobbyPage'
import ProfilePage from './pages/ProfilePage'

function HomeRoute() {
  const { user, isGuest } = useAuth()
  if (user || isGuest) {
    return <DashboardPage />
  }
  return <Navigate to={ROUTES.AUTH} replace />
}

const PROTECTED_PAGES = [
  { path: ROUTES.PLAY, element: <PlayLobbyPage /> },
  { path: ROUTES.GAME, element: <GameRoomPage /> },
  { path: ROUTES.HISTORY, element: <MatchHistoryPage /> },
  { path: ROUTES.PROFILE, element: <ProfilePage /> },
  { path: ROUTES.MODERATION, element: <ModerationPage /> },
]

function ApplicationRoutes() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path={ROUTES.HOME} element={<HomeRoute />} />
        <Route path={ROUTES.AUTH} element={<AuthPage />} />
        <Route path={ROUTES.AI} element={<PlayAIPage />} />
        <Route path={ROUTES.PUZZLES} element={<DailyPuzzlePage />} />
        <Route path={ROUTES.LOCAL} element={<LocalGamePage />} />
        <Route path={ROUTES.LEADERBOARD} element={<LeaderboardPage />} />
        <Route path={ROUTES.GAME_REPLAY} element={<GameReplayPage />} />
        {PROTECTED_PAGES.map((page) => (
          <Route
            key={page.path}
            path={page.path}
            element={<ProtectedRoute>{page.element}</ProtectedRoute>}
          />
        ))}
        <Route path="*" element={<Navigate to={ROUTES.HOME} replace />} />
      </Route>
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <ApplicationRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
