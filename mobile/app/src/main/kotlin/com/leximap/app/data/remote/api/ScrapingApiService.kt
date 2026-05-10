package com.leximap.app.data.remote.api

import com.leximap.app.data.remote.dto.jurisdiction.ScrapeJobResponseDto
import retrofit2.Response
import retrofit2.http.GET
import retrofit2.http.Query

interface ScrapingApiService {
    @GET("api/scraping/sources")
    suspend fun listSources(): Response<List<String>>

    @GET("api/scraping/jobs")
    suspend fun listJobs(
        @Query("jurisdiction_id") jurisdictionId: String? = null,
    ): Response<List<ScrapeJobResponseDto>>
}
