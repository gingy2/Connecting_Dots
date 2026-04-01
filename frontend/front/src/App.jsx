import React, { useState } from 'react'
import {createBrowserRouter, RouterProvider} from "react-router-dom";
import Navbar from './Components/Navbar';
import LoginModal from './Components/Modal/LoginModal';
import { AuthProvider, useAuth } from './hooks/useAuth';
import SignupModal from './Components/Modal/SignupModal';

const LootLayout=()=>{
  const [isLoginOpen, setIsLoginOpen]=useState(false);
  const [isSignupOpen, setSignupOpen]=useState(false);

  const onLoginClick=()=>{
    setSignupOpen(false);
    setIsLoginOpen(true);
  }

  const onSignupClick=()=>{
    setSignupOpen(true);
    setIsLoginOpen(false);
  }

  const handleCloseModals=()=>{
    setIsLoginOpen(false);
    setSignupOpen(false);
  }

  {/*인증상태를 앱 전체에 공유하기 위한 컴포넌트 */}
  return(
    <AuthProvider>
      <Navbar onLoginClick={onLoginClick} onSignupClick={onSignupClick} />
      <LoginModal isOpen={isLoginOpen}
      onClose={handleCloseModals}
      onSignupClick={onSignupClick} />

      <SignupModal isOpen={isSignupOpen}
      onClose={handleCloseModals}
      onLoginClick={onLoginClick} />
    </AuthProvider>
  )
}


const router=createBrowserRouter([
  {
    path:"/",
    element:<LootLayout />,
  },
]);

{/*RouterProvider : 앱 전체에 라우터 적용 */}
const App=()=>{
  return <RouterProvider router={router} />
}
export default App