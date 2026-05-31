package com.leximap.app.data.remote.api

import com.leximap.app.data.remote.dto.auth.LoginRequestDto
import com.leximap.app.data.remote.dto.auth.RegisterRequestDto
import com.leximap.app.data.remote.dto.auth.TokenResponseDto
import com.leximap.app.data.remote.dto.auth.UserResponseDto
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST

interface AuthApiService {
    @POST("auth/register")
    suspend fun register(@Body body: RegisterRequestDto): Response<Unit>

    @POST("auth/login")
    suspend fun login(@Body body: LoginRequestDto): Response<TokenResponseDto>

    @GET("auth/me")
    suspend fun me(): Response<UserResponseDto>
}
