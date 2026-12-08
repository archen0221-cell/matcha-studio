def test_guest_can_open_matcha_studio_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Matcha Studio" in response.data


def test_homepage_includes_about_section_after_hero(client):
    response = client.get("/")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert page.index('class="hero"') < page.index('class="intro home-about"')
    about_section = page[page.index('class="intro home-about"'):]
    assert 'id="about"' in about_section
    assert 'aria-labelledby="about-title"' in about_section
    assert "A LITTLE ABOUT US" in about_section
    assert "More than just matcha." in about_section
    assert "A space to discover, create, and share your perfect cup." in about_section
    about_text = " ".join(about_section.split())
    assert (
        "Matcha Studio brings matcha lovers together through recipes, inspiration, "
        "and creativity. Whether you enjoy a classic matcha latte or love "
        "experimenting with new flavors, there's always something new to discover."
        in about_text
    )
    assert about_section.count('class="home-about-feature"') == 3
    assert "Explore curated recipes and community creations." in about_section
    assert "Customize drinks and experiment with flavors." in about_section
    assert "Keep your favorite recipes and variations." in about_section

    discover = client.get("/recipes")
    assert b"More than just matcha." not in discover.data
