package simulations

import io.gatling.core.Predef._
import io.gatling.http.Predef._
import scala.concurrent.duration._

class RegisterLoadTest extends Simulation {

  // Configuração HTTP
  val httpProtocol = http
    .baseUrl("http://localhost:8000")
    .acceptHeader("application/json")
    .contentTypeHeader("application/json")

  // Feeder para gerar usuários únicos
  val userFeeder = Iterator.from(1).map(i => Map("userId" -> i))

  // Cenário de teste
  val registerScenario = scenario("Register Load Test")
    .feed(userFeeder)
    .exec(
      http("Register User")
        .post("/register")
        .body(StringBody(session => s"""
          {
            "username": "user${session("userId").as[Int]}",
            "password": "password123"
          }
        """)).asJson
        .check(status.in(200, 201))
        .check(jsonPath("$.username").exists)
        .check(jsonPath("$.id").exists)
        .check(jsonPath("$.balance").is("1000.0"))
    )

  // Configuração de injeção de usuários
  setUp(
    registerScenario.inject(
      rampUsers(10000).during(30.seconds)
    )
  ).protocols(httpProtocol)
   .assertions(
     global.responseTime.max.lt(5000),     // Tempo máximo de resposta: 5s
     global.responseTime.mean.lt(1000),    // Tempo médio de resposta: 1s
     global.responseTime.percentile3.lt(2000), // 95% das requisições em menos de 2s
     global.successfulRequests.percent.gt(95)  // Taxa de sucesso > 95%
   )
}
