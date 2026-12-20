import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { ROUTES } from './app/routes'
import AppLayout from './components/AppLayout'
import ProtectedRoute from './components/ProtectedRoute'
import { AuthProvider, useAuth } from './context/AuthContext'
import AuthPage from './pages/AuthPage'
import DashboardPage from './pages/DashboardPage'
import GameRoomPage from './pages/GameRoomPage'
import LocalGamePage from './pages/LocalGamePage'
import ModerationPage from './pages/ModerationPage'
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
  { path: ROUTES.PROFILE, element: <ProfilePage /> },
  { path: ROUTES.MODERATION, element: <ModerationPage /> },
]

function ApplicationRoutes() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path={ROUTES.HOME} element={<HomeRoute />} />
        <Route path={ROUTES.AUTH} element={<AuthPage />} />
        <Route path={ROUTES.LOCAL} element={<LocalGamePage />} />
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
