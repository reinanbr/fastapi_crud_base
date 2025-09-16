package simulations

import io.gatling.core.Predef._
import io.gatling.http.Predef._
import scala.concurrent.duration._

class SimpleRegisterTest extends Simulation {

  // Configuração HTTP para Flask
  val httpProtocol = http
    .baseUrl("http://localhost:8000")
    .acceptHeader("application/json")
    .contentTypeHeader("application/json")

  // Feeder para gerar usuários únicos
  val userFeeder = Iterator.from(1).map(i => Map("userId" -> i))

  // Cenário de teste simplificado
  val registerScenario = scenario("Simple Register Test")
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
    )

  // Configuração de injeção: teste menor para demonstração
  setUp(
    registerScenario.inject(
      rampUsers(100).during(10.seconds)  // 100 usuários em 10 segundos
    )
  ).protocols(httpProtocol)
   .assertions(
     global.responseTime.max.lt(5000),
     global.responseTime.mean.lt(1000),
     global.successfulRequests.percent.gt(90)
   )
}
